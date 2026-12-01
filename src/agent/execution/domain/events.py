"""Domain events of a Run. A run is persisted as the append-only list of these events.

Events carry JSON-ready data only (str, int, bool, None, dict, tuple), so that the log can be written and
replayed without knowing any other class.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

JsonDict = dict[str, Any]


@dataclass(frozen=True)
class RunStarted:
    run_id: str
    ticket_id: str
    flow: str
    skill: str
    role: str
    system: str
    prompt: str
    tools: tuple[str, ...]
    max_steps: int
    token_limit: int
    dry_run: bool
    gates: tuple[tuple[str, str], ...]  # (kind, reason) of gates that must be approved before the first step
    at: str


@dataclass(frozen=True)
class StepCompleted:
    run_id: str
    index: int
    text: str
    tool_calls: tuple[JsonDict, ...]
    tool_results: tuple[JsonDict, ...]
    feedback: str
    input_tokens: int
    output_tokens: int
    duration_ms: int
    at: str
    provider_content: tuple[JsonDict, ...] = ()  # the provider's own blocks, replayed verbatim; opaque here


@dataclass(frozen=True)
class GateRequested:
    run_id: str
    gate_id: str
    kind: str
    reason: str
    call_id: str | None  # the tool call waiting for approval; None for a gate before the first step
    turn: JsonDict | None  # the model turn in progress, kept so that resume does not ask the model again
    at: str


@dataclass(frozen=True)
class GateApproved:
    run_id: str
    gate_id: str
    by: str
    note: str
    at: str


@dataclass(frozen=True)
class GateRejected:
    run_id: str
    gate_id: str
    by: str
    note: str
    at: str


@dataclass(frozen=True)
class HandoffProduced:
    run_id: str
    handoff: JsonDict
    at: str


@dataclass(frozen=True)
class RunCompleted:
    run_id: str
    steps: int
    total_tokens: int
    at: str


@dataclass(frozen=True)
class RunFailed:
    run_id: str
    stop_reason: str
    detail: str
    at: str


@dataclass(frozen=True)
class ContextCompacted:
    run_id: str
    upto_step: int  # tool results of steps with index <= upto_step were dropped from the model context
    dropped: int
    at: str


RunEvent = (
    RunStarted
    | StepCompleted
    | GateRequested
    | GateApproved
    | GateRejected
    | HandoffProduced
    | RunCompleted
    | RunFailed
    | ContextCompacted
)

EVENT_TYPES: dict[str, type] = {
    cls.__name__: cls
    for cls in (
        RunStarted,
        StepCompleted,
        GateRequested,
        GateApproved,
        GateRejected,
        HandoffProduced,
        RunCompleted,
        RunFailed,
        ContextCompacted,
    )
}
