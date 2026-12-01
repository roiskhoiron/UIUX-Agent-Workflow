"""ModelPort adapter for the Anthropic Messages API. The only module that imports the provider SDK.

Anti-corruption layer: runtime types go in, SDK calls happen here, runtime types come out. The SDK's own
content blocks travel through the runtime as opaque dictionaries (`provider_content`) and are replayed
unchanged, because thinking blocks are bound to the conversation that produced them.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any

from agent.execution.application.ports import (
    Message,
    ModelError,
    ModelRequest,
    ModelResponse,
    ToolCall,
)
from agent.integration.application.settings import ModelSettings

FALLBACK_BETA = "server-side-fallback-2026-07-01"
_THINKING = ("thinking", "redacted_thinking")
# Fields of each block type that the API accepts back. Unknown block types are replayed whole.
_REPLAY_FIELDS = {
    "text": ("type", "text"),
    "tool_use": ("type", "id", "name", "input"),
    "thinking": ("type", "thinking", "signature"),
    "redacted_thinking": ("type", "data"),
}


class AnthropicModelAdapter:
    def __init__(self, settings: ModelSettings, client: Any | None = None) -> None:
        self._settings = settings
        self._client = client if client is not None else _client(settings)

    def complete(self, request: ModelRequest) -> ModelResponse:
        import anthropic

        try:
            response = self._create(build_params(request, self._settings))
        except anthropic.APIConnectionError as error:  # includes timeouts; the SDK already retried with backoff
            raise ModelError(f"tidak terjangkau setelah percobaan ulang: {error}") from error
        except anthropic.RateLimitError as error:
            raise ModelError(f"dibatasi laju (429) setelah percobaan ulang: {error.message}") from error
        except anthropic.APIStatusError as error:  # 4xx are not retried: the request itself is wrong
            raise ModelError(f"API menolak ({error.status_code}): {error.message}") from error
        except anthropic.AnthropicError as error:  # anything else the SDK reports, e.g. an unreadable response
            raise ModelError(f"SDK melaporkan galat: {error}") from error
        except TypeError as error:
            if "authentication" not in str(error):
                raise
            name = self._settings.api_key_env
            raise ModelError(f"kredensial model tidak ditemukan: isi variabel lingkungan {name}") from error
        return parse_response(response.to_dict())

    def _create(self, params: dict[str, Any]) -> Any:
        if self._settings.fallbacks:
            return self._client.beta.messages.create(
                betas=[FALLBACK_BETA], fallbacks=self._settings.fallbacks, **params
            )
        return self._client.messages.create(**params)


def create(settings: ModelSettings) -> AnthropicModelAdapter:
    """Entry point looked up by provider name (see providers.py)."""
    return AnthropicModelAdapter(settings)


def _client(settings: ModelSettings) -> Any:
    try:
        import anthropic
    except ImportError as error:
        raise ModelError("paket 'anthropic' belum terpasang: pip install 'uiux-agent-runtime[anthropic]'") from error
    options: dict[str, Any] = {
        "base_url": settings.base_url,
        "timeout": settings.timeout_seconds,
        "max_retries": settings.max_retries,  # the SDK retries 408/409/429/5xx and connection errors, with backoff
    }
    key = os.environ.get(settings.api_key_env) if settings.api_key_env else None
    if key:
        options["api_key"] = key
    return anthropic.Anthropic(**options)  # without a key the SDK resolves its other credential sources


def build_params(request: ModelRequest, settings: ModelSettings) -> dict[str, Any]:
    params: dict[str, Any] = {
        "model": settings.model,
        "max_tokens": min(request.max_output_tokens, settings.max_output_tokens),
        "system": request.system,
        "messages": [_message(m, strip_thinking=request.history_edited) for m in request.messages],
        "tools": [
            {"name": t.name, "description": t.description, "input_schema": dict(t.input_schema)} for t in request.tools
        ],
    }
    if settings.effort:
        params["output_config"] = {"effort": settings.effort}
    if settings.prompt_caching:
        params["cache_control"] = {"type": "ephemeral"}
    return params


def _message(message: Message, *, strip_thinking: bool) -> dict[str, Any]:
    if message.role == "assistant":
        return {"role": "assistant", "content": _assistant_content(message, strip_thinking)}
    content: list[dict[str, Any]] = [
        {"type": "tool_result", "tool_use_id": r.call_id, "content": r.content, "is_error": r.is_error}
        for r in message.tool_results
    ]  # every result of a turn goes back in one user message
    if message.text:
        content.append({"type": "text", "text": message.text})
    return {"role": "user", "content": content}


def _assistant_content(message: Message, strip_thinking: bool) -> list[dict[str, Any]]:
    if message.provider_content:
        blocks = [_replayable(b) for b in message.provider_content]
        if strip_thinking:  # the history was edited, so earlier thinking blocks no longer match it: send none
            blocks = [b for b in blocks if b.get("type") not in _THINKING]
        return blocks
    content: list[dict[str, Any]] = [{"type": "text", "text": message.text}] if message.text else []
    content += [
        {"type": "tool_use", "id": c.id, "name": c.name, "input": dict(c.arguments)} for c in message.tool_calls
    ]
    return content


def _replayable(block: Mapping[str, Any]) -> dict[str, Any]:
    keep = _REPLAY_FIELDS.get(str(block.get("type")))
    return {k: block[k] for k in keep if k in block} if keep else dict(block)


def parse_response(response: Mapping[str, Any]) -> ModelResponse:
    stop = response.get("stop_reason")
    if stop == "refusal":
        details = response.get("stop_details") or {}
        raise ModelError(f"model menolak permintaan (kategori: {details.get('category') or 'tidak disebut'})")
    if stop == "max_tokens":
        raise ModelError("jawaban terpotong oleh max_tokens: naikkan model.max_output_tokens")
    content = [dict(b) for b in response.get("content") or []]
    text = "".join(str(b.get("text", "")) for b in content if b.get("type") == "text")
    calls = tuple(
        ToolCall(str(b["id"]), str(b["name"]), dict(b.get("input") or {}))
        for b in content
        if b.get("type") == "tool_use"
    )
    usage = response.get("usage") or {}
    read = int(usage.get("cache_read_input_tokens") or 0) + int(usage.get("cache_creation_input_tokens") or 0)
    return ModelResponse(
        text=text,
        tool_calls=calls,
        input_tokens=int(usage.get("input_tokens") or 0) + read,
        output_tokens=int(usage.get("output_tokens") or 0),
        provider_content=tuple(content),
    )
