"""The Anthropic adapter, driven through the real SDK against a local stub HTTP server. No network, no key."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

pytest.importorskip("anthropic")

from agent.execution.application.ports import (  # noqa: E402
    Message,
    ModelError,
    ModelRequest,
    ToolCall,
    ToolResult,
    ToolSpec,
)
from agent.integration.application.settings import ModelSettings  # noqa: E402
from agent.integration.infrastructure.anthropic_model import (  # noqa: E402
    AnthropicModelAdapter,
    build_params,
    parse_response,
)

THINKING = {"type": "thinking", "thinking": "", "signature": "sig-1"}
TOOL_USE = {
    "type": "tool_use",
    "id": "toolu_1",
    "name": "read_file",
    "input": {"path": "a.txt"},
    "caller": {"type": "direct"},
}
REPLY = {
    "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-opus-5-5", "stop_reason": "tool_use",
    "stop_sequence": None,
    "content": [THINKING, {"type": "text", "text": "Aku baca dulu."}, TOOL_USE],
    "usage": {"input_tokens": 100, "output_tokens": 30, "cache_read_input_tokens": 900, "cache_creation_input_tokens": 50},
}  # fmt: skip
TOOLS = (ToolSpec("read_file", "Baca berkas", {"type": "object", "properties": {"path": {"type": "string"}}}),)


class Stub(BaseHTTPRequestHandler):
    replies: list[tuple[int, dict]] = []
    seen: list[dict] = []

    def do_POST(self):  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        Stub.seen.append({"path": self.path, "body": body, "beta": self.headers.get("anthropic-beta", ""),
                          "key": self.headers.get("x-api-key", "") + self.headers.get("authorization", "")})  # fmt: skip
        status, payload = Stub.replies.pop(0) if Stub.replies else (200, REPLY)
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


@pytest.fixture
def server(monkeypatch):
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        monkeypatch.delenv(name, raising=False)  # the stub is local; no proxy in between
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    monkeypatch.setenv("UJI_KUNCI", "sk-kunci-uji")
    Stub.replies, Stub.seen = [], []
    httpd = HTTPServer(("127.0.0.1", 0), Stub)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_port}"
    httpd.shutdown()


def settings(base_url, **over):
    base = dict(model="claude-opus-5-5", api_key_env="UJI_KUNCI", base_url=base_url, timeout_seconds=5, max_retries=0,
                fallbacks="", effort="")  # fmt: skip
    base.update(over)
    return ModelSettings(**base)


def request(**over):
    base = dict(system="sistem", messages=(Message("user", "kerjakan"),), tools=TOOLS, max_output_tokens=4096)
    base.update(over)
    return ModelRequest(**base)


def test_request_and_response_cross_the_port_as_runtime_types(server):
    response = AnthropicModelAdapter(settings(server)).complete(request())
    sent = Stub.seen[0]
    assert sent["path"] == "/v1/messages" and sent["key"].endswith("sk-kunci-uji")  # header name is the SDK's business
    body = sent["body"]
    assert body["model"] == "claude-opus-5-5" and body["max_tokens"] == 4096 and body["system"] == "sistem"
    assert body["messages"] == [{"role": "user", "content": [{"type": "text", "text": "kerjakan"}]}]
    assert body["tools"] == [{"name": "read_file", "description": "Baca berkas", "input_schema": TOOLS[0].input_schema}]
    assert body["cache_control"] == {"type": "ephemeral"}
    for absent in ("thinking", "temperature", "tool_choice", "output_config", "fallbacks"):
        assert absent not in body
    assert response.text == "Aku baca dulu." and response.tool_calls == (
        ToolCall("toolu_1", "read_file", {"path": "a.txt"}),
    )
    assert response.input_tokens == 1050 and response.output_tokens == 30  # cached input counts as input
    assert response.provider_content[0] == THINKING and len(response.provider_content) == 3


def test_history_replays_provider_blocks_unchanged_and_all_results_in_one_user_message(server):
    first = parse_response(REPLY)
    history = (
        Message("user", "kerjakan"),
        Message("assistant", first.text, first.tool_calls, provider_content=first.provider_content),
        Message(
            "user",
            "perbaiki",
            tool_results=(ToolResult("toolu_1", "isi", is_error=False), ToolResult("toolu_2", "gagal", is_error=True)),
        ),
    )
    AnthropicModelAdapter(settings(server)).complete(request(messages=history))
    sent = Stub.seen[0]["body"]["messages"]
    assert sent[1] == {
        "role": "assistant",
        "content": [
            THINKING,
            {"type": "text", "text": "Aku baca dulu."},
            {"type": "tool_use", "id": "toolu_1", "name": "read_file", "input": {"path": "a.txt"}},
        ],
    }  # fmt: skip  (response-only fields such as "caller" are not sent back)
    assert sent[2]["content"] == [
        {"type": "tool_result", "tool_use_id": "toolu_1", "content": "isi", "is_error": False},
        {"type": "tool_result", "tool_use_id": "toolu_2", "content": "gagal", "is_error": True},
        {"type": "text", "text": "perbaiki"},
    ]


def test_edited_history_is_sent_without_thinking_blocks():
    first = parse_response(REPLY)
    history = (
        Message("user", "x"),
        Message("assistant", first.text, first.tool_calls, provider_content=first.provider_content),
    )
    params = build_params(request(messages=history, history_edited=True), settings("https://api.anthropic.com"))
    assert [b["type"] for b in params["messages"][1]["content"]] == ["text", "tool_use"]
    kept = build_params(request(messages=history), settings("https://api.anthropic.com"))
    assert kept["messages"][1]["content"][0] == THINKING


def test_assistant_turn_without_provider_blocks_is_rebuilt_from_runtime_types():
    history = (Message("user", "x"), Message("assistant", "", (ToolCall("c1", "read_file", {"path": "a"}),)))
    params = build_params(request(messages=history), settings("https://api.anthropic.com", prompt_caching=False))
    assert params["messages"][1]["content"] == [
        {"type": "tool_use", "id": "c1", "name": "read_file", "input": {"path": "a"}}
    ]
    assert "cache_control" not in params


def test_effort_and_fallbacks_come_from_config(server):
    AnthropicModelAdapter(settings(server, effort="high", fallbacks="default", max_output_tokens=1000)).complete(
        request()
    )
    sent = Stub.seen[0]
    assert sent["body"]["output_config"] == {"effort": "high"} and sent["body"]["fallbacks"] == "default"
    assert "server-side-fallback-2026-07-01" in sent["beta"] and sent["body"]["max_tokens"] == 1000


def test_refusal_and_truncation_are_model_errors():
    with pytest.raises(ModelError, match="menolak permintaan \\(kategori: cyber\\)"):
        parse_response(
            {**REPLY, "stop_reason": "refusal", "stop_details": {"type": "refusal", "category": "cyber"}, "content": []}
        )
    with pytest.raises(ModelError, match="terpotong oleh max_tokens"):
        parse_response({**REPLY, "stop_reason": "max_tokens"})


def test_api_errors_become_model_errors(server):
    error = {"type": "error", "error": {"type": "invalid_request_error", "message": "model tidak dikenal"}}
    Stub.replies = [(400, error)]
    with pytest.raises(ModelError, match="API menolak \\(400\\)"):
        AnthropicModelAdapter(settings(server)).complete(request())
    Stub.replies = [(429, {"type": "error", "error": {"type": "rate_limit_error", "message": "pelan"}})]
    with pytest.raises(ModelError, match="dibatasi laju"):
        AnthropicModelAdapter(settings(server)).complete(request())
    assert len(Stub.seen) == 2  # max_retries=0: one request each
    with pytest.raises(ModelError, match="tidak terjangkau"):
        AnthropicModelAdapter(settings("http://127.0.0.1:9")).complete(request())


def test_transient_errors_are_retried_by_the_sdk_but_client_errors_are_not(server):
    overloaded = {"type": "error", "error": {"type": "overloaded_error", "message": "sibuk"}}
    Stub.replies = [(529, overloaded), (200, REPLY)]
    response = AnthropicModelAdapter(settings(server, max_retries=2)).complete(request())
    assert response.text == "Aku baca dulu." and len(Stub.seen) == 2
    Stub.seen.clear()
    Stub.replies = [(400, {"type": "error", "error": {"type": "invalid_request_error", "message": "salah"}})]
    with pytest.raises(ModelError):
        AnthropicModelAdapter(settings(server, max_retries=2)).complete(request())
    assert len(Stub.seen) == 1


def test_missing_credentials_and_other_sdk_errors_are_model_errors(server, monkeypatch, tmp_path):
    for name in ("UJI_KUNCI", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))  # no stored profile either
    with pytest.raises(ModelError, match="kredensial model tidak ditemukan: isi variabel lingkungan UJI_KUNCI"):
        AnthropicModelAdapter(settings(server)).complete(request())
    assert Stub.seen == []  # nothing was sent

    import anthropic

    class Broken:
        class messages:  # noqa: N801
            @staticmethod
            def create(**_):
                raise anthropic.AnthropicError("jawaban tidak terbaca")

    with pytest.raises(ModelError, match="SDK melaporkan galat: jawaban tidak terbaca"):
        AnthropicModelAdapter(settings(server), client=Broken()).complete(request())

    class Bug:
        class messages:  # noqa: N801
            @staticmethod
            def create(**_):
                raise TypeError("bug di kode kita")

    with pytest.raises(TypeError, match="bug di kode kita"):  # an unrelated TypeError is not swallowed
        AnthropicModelAdapter(settings(server), client=Bug()).complete(request())
