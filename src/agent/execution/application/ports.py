"""Ports of the execution context, and the types that cross them (the context's published language).

Adapters import from here, never from the execution domain.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Literal, Protocol

from agent.execution.domain.events import RunEvent
from agent.execution.domain.model import StopReason, ToolCall, ToolResult
from agent.shared.kernel import RunId

__all__ = [
    "LoopSettings",
    "Message",
    "ModelError",
    "ModelPort",
    "ModelRequest",
    "ModelResponse",
    "OutputCheck",
    "PolicyPort",
    "PolicyVerdict",
    "RunEvent",
    "RunRepository",
    "StopReason",
    "ToolCall",
    "ToolContext",
    "ToolPort",
    "ToolResult",
    "ToolSpec",
]


@dataclass(frozen=True)
class Message:
    role: Literal["user", "assistant"]
    text: str = ""
    tool_calls: tuple[ToolCall, ...] = ()
    tool_results: tuple[ToolResult, ...] = ()
    provider_content: tuple[Mapping[str, Any], ...] = ()  # opaque: only the adapter that produced it reads it


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    input_schema: Mapping[str, Any]


@dataclass(frozen=True)
class ModelRequest:
    system: str
    messages: tuple[Message, ...]
    tools: tuple[ToolSpec, ...]
    max_output_tokens: int
    history_edited: bool = False  # earlier turns were compacted; adapters that bind history must adapt


@dataclass(frozen=True)
class ModelResponse:
    text: str = ""
    tool_calls: tuple[ToolCall, ...] = ()
    input_tokens: int = 0
    output_tokens: int = 0
    provider_content: tuple[Mapping[str, Any], ...] = ()


class ModelError(Exception):
    """The model could not be reached or answered unusably, after the adapter's own retries."""


class ModelPort(Protocol):
    def complete(self, request: ModelRequest) -> ModelResponse: ...


@dataclass(frozen=True)
class ToolContext:
    run_id: str
    ticket_id: str
    role: str
    dry_run: bool


class ToolPort(Protocol):
    def specs(self, names: Sequence[str]) -> tuple[ToolSpec, ...]: ...

    def execute(self, call: ToolCall, context: ToolContext) -> ToolResult: ...


@dataclass(frozen=True)
class PolicyVerdict:
    effect: Literal["allow", "deny", "needs_approval"]
    reason: str = ""
    gate_kind: str = ""


class PolicyPort(Protocol):
    def check(self, role: str, call: ToolCall) -> PolicyVerdict: ...


class RunRepository(Protocol):
    """Append-only event log per run."""

    def append(self, run_id: RunId, events: Sequence[RunEvent]) -> None: ...

    def load(self, run_id: RunId) -> list[RunEvent]: ...

    def exists(self, run_id: RunId) -> bool: ...

    def list_ids(self) -> list[str]: ...


@dataclass(frozen=True)
class OutputCheck:
    """Verdict on a role's final answer: a valid handoff payload, or what is wrong with it."""

    payload: Mapping[str, Any] | None = None
    error: str = ""

    @property
    def ok(self) -> bool:
        return self.payload is not None


class OutputContract(Protocol):
    def __call__(self, text: str) -> OutputCheck: ...


@dataclass(frozen=True)
class LoopSettings:
    max_output_tokens: int = 4096
    context_limit_tokens: int = 150_000
    compact_at: float = 0.8  # compact when the estimated context passes this share of the limit
    compact_keep_steps: int = 4  # tool results of the newest steps are always kept
    max_policy_denials: int = 3
    max_invalid_outputs: int = 2
    extra: Mapping[str, Any] = field(default_factory=dict)
