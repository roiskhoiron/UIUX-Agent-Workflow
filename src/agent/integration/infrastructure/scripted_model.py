"""A scripted fake ModelPort. Used by tests, evals, and `--provider fake`: no network, no key."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from typing import Any

from agent.execution.application.ports import ModelError, ModelRequest, ModelResponse, ToolCall

Reply = ModelResponse | Exception | Callable[[ModelRequest], ModelResponse]


def say(text: str, *, tokens: int = 20) -> ModelResponse:
    return ModelResponse(text=text, input_tokens=tokens, output_tokens=tokens)


def call(name: str, *, id: str = "", text: str = "", tokens: int = 20, **arguments: Any) -> ModelResponse:
    return ModelResponse(
        text=text, tool_calls=(ToolCall(id or f"c-{name}", name, arguments),), input_tokens=tokens, output_tokens=tokens
    )


def handoff(status: str = "selesai", summary: str = "selesai", *, tokens: int = 20, **fields: Any) -> ModelResponse:
    return say(json.dumps({"status": status, "summary": summary, **fields}, ensure_ascii=False), tokens=tokens)


class ScriptedModel:
    """Answers from a script, in order. When the script runs out it either answers with `fallback`
    (e.g. a finished handoff, so a whole flow can be walked) or fails like an unreachable model."""

    def __init__(
        self, script: Iterable[Reply] = (), *, fallback: Callable[[ModelRequest], ModelResponse] | None = None
    ):
        self._script = list(script)
        self._fallback = fallback
        self.requests: list[ModelRequest] = []

    @staticmethod
    def always_done() -> ScriptedModel:
        return ScriptedModel(fallback=lambda _request: handoff(summary="langkah selesai (model tiruan)"))

    def complete(self, request: ModelRequest) -> ModelResponse:
        self.requests.append(request)
        if not self._script:
            if self._fallback is None:
                raise ModelError("skrip model tiruan habis")
            return self._fallback(request)
        reply = self._script.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply(request) if callable(reply) else reply
