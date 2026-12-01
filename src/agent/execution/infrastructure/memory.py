"""In-memory adapters of the execution ports, for tests and evals."""

from __future__ import annotations

from collections.abc import Callable, Sequence

from agent.execution.application.ports import (
    PolicyVerdict,
    RunEvent,
    ToolCall,
    ToolContext,
    ToolResult,
    ToolSpec,
)
from agent.shared.kernel import RunId


class InMemoryRunRepository:
    def __init__(self) -> None:
        self.logs: dict[str, list[RunEvent]] = {}

    def append(self, run_id: RunId, events: Sequence[RunEvent]) -> None:
        if events:
            self.logs.setdefault(run_id.value, []).extend(events)

    def load(self, run_id: RunId) -> list[RunEvent]:
        return list(self.logs[run_id.value])

    def exists(self, run_id: RunId) -> bool:
        return run_id.value in self.logs

    def list_ids(self) -> list[str]:
        return sorted(self.logs)


class FakeClock:
    """Deterministic clock: every reading moves one second forward."""

    def __init__(self) -> None:
        self.ticks = 0

    def now(self) -> str:
        self.ticks += 1
        return f"2026-01-01T00:{self.ticks // 60:02d}:{self.ticks % 60:02d}+00:00"

    def monotonic_ms(self) -> int:
        self.ticks += 1
        return self.ticks * 1000


class InMemoryTools:
    """ToolPort whose tools are plain functions; records every executed call."""

    def __init__(self, handlers: dict[str, Callable[[ToolCall, ToolContext], str]] | None = None) -> None:
        self.handlers = handlers or {}
        self.executed: list[ToolCall] = []

    def specs(self, names: Sequence[str]) -> tuple[ToolSpec, ...]:
        return tuple(ToolSpec(n, n, {"type": "object"}) for n in names)

    def execute(self, call: ToolCall, context: ToolContext) -> ToolResult:
        self.executed.append(call)
        handler = self.handlers.get(call.name)
        if handler is None:
            return ToolResult(call.id, f"alat tidak dikenal: {call.name}", is_error=True)
        return ToolResult(call.id, handler(call, context))


class StaticPolicy:
    """PolicyPort from a function; default allows everything."""

    def __init__(self, rule: Callable[[str, ToolCall], PolicyVerdict] | None = None) -> None:
        self._rule = rule

    def check(self, role: str, call: ToolCall) -> PolicyVerdict:
        return self._rule(role, call) if self._rule else PolicyVerdict("allow")
