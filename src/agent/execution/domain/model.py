"""Execution domain: the Run aggregate and its value objects. Pure: no I/O, no clock, no model."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from enum import StrEnum
from typing import Any

from agent.execution.domain.events import (
    ContextCompacted,
    GateApproved,
    GateRejected,
    GateRequested,
    HandoffProduced,
    JsonDict,
    RunCompleted,
    RunEvent,
    RunFailed,
    RunStarted,
    StepCompleted,
)
from agent.shared.kernel import DomainError, RunId, TicketId


class StopReason(StrEnum):
    COMPLETED = "completed"
    MAX_STEPS = "max_steps"
    TOKEN_BUDGET = "token_budget"
    GATE_PENDING = "gate_pending"
    POLICY_DENIED = "policy_denied"
    FATAL_ERROR = "fatal_error"


_FAILURES = {StopReason.MAX_STEPS, StopReason.TOKEN_BUDGET, StopReason.POLICY_DENIED, StopReason.FATAL_ERROR}


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: Mapping[str, Any]

    def to_dict(self) -> JsonDict:
        return {"id": self.id, "name": self.name, "arguments": dict(self.arguments)}

    @staticmethod
    def from_dict(data: Mapping[str, Any]) -> ToolCall:
        return ToolCall(id=str(data["id"]), name=str(data["name"]), arguments=dict(data.get("arguments") or {}))


@dataclass(frozen=True)
class ToolResult:
    call_id: str
    content: str
    is_error: bool = False
    denied: bool = False
    truncated: bool = False
    by_human: bool = False  # refused by a person at a gate, not by the permission policy

    def to_dict(self) -> JsonDict:
        return {
            "call_id": self.call_id,
            "content": self.content,
            "is_error": self.is_error,
            "denied": self.denied,
            "truncated": self.truncated,
            "by_human": self.by_human,
        }

    @staticmethod
    def from_dict(data: Mapping[str, Any]) -> ToolResult:
        return ToolResult(
            call_id=str(data["call_id"]),
            content=str(data.get("content", "")),
            is_error=bool(data.get("is_error", False)),
            denied=bool(data.get("denied", False)),
            truncated=bool(data.get("truncated", False)),
            by_human=bool(data.get("by_human", False)),
        )


@dataclass(frozen=True)
class TokenBudget:
    limit: int
    used: int = 0

    def __post_init__(self) -> None:
        if self.limit <= 0:
            raise DomainError("batas token harus lebih dari 0")
        if self.used < 0:
            raise DomainError("token terpakai tidak boleh negatif")

    def spend(self, tokens: int) -> TokenBudget:
        if tokens < 0:
            raise DomainError("jumlah token tidak boleh negatif")
        return TokenBudget(self.limit, self.used + tokens)

    @property
    def exhausted(self) -> bool:
        return self.used >= self.limit

    @property
    def remaining(self) -> int:
        return max(self.limit - self.used, 0)


@dataclass(frozen=True)
class Turn:
    """One model response and the tool results gathered for it so far."""

    text: str
    tool_calls: tuple[ToolCall, ...] = ()
    tool_results: tuple[ToolResult, ...] = ()
    input_tokens: int = 0
    output_tokens: int = 0
    provider_content: tuple[JsonDict, ...] = ()  # opaque blocks from the model provider, replayed as they came

    def with_result(self, result: ToolResult) -> Turn:
        return replace(self, tool_results=(*self.tool_results, result))

    def remaining_calls(self) -> tuple[ToolCall, ...]:
        done = {r.call_id for r in self.tool_results}
        return tuple(c for c in self.tool_calls if c.id not in done)

    def to_dict(self) -> JsonDict:
        return {
            "text": self.text,
            "tool_calls": [c.to_dict() for c in self.tool_calls],
            "tool_results": [r.to_dict() for r in self.tool_results],
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "provider_content": [dict(b) for b in self.provider_content],
        }

    @staticmethod
    def from_dict(data: Mapping[str, Any]) -> Turn:
        return Turn(
            text=str(data.get("text", "")),
            tool_calls=tuple(ToolCall.from_dict(c) for c in data.get("tool_calls", ())),
            tool_results=tuple(ToolResult.from_dict(r) for r in data.get("tool_results", ())),
            input_tokens=int(data.get("input_tokens", 0)),
            output_tokens=int(data.get("output_tokens", 0)),
            provider_content=tuple(dict(b) for b in data.get("provider_content", ())),
        )


@dataclass(frozen=True)
class Step:
    index: int
    text: str
    tool_calls: tuple[ToolCall, ...]
    tool_results: tuple[ToolResult, ...]
    feedback: str
    input_tokens: int
    output_tokens: int
    duration_ms: int
    at: str
    provider_content: tuple[JsonDict, ...] = ()


@dataclass(frozen=True)
class PendingGate:
    gate_id: str
    kind: str
    reason: str
    call_id: str | None
    requested_at: str


@dataclass
class Run:
    """Aggregate root. Owns its Steps. Every change is an event; state is the fold of the events."""

    id: RunId
    ticket_id: TicketId
    flow: str
    skill: str
    role: str
    system: str
    prompt: str
    tools: tuple[str, ...]
    max_steps: int
    budget: TokenBudget
    dry_run: bool
    required_gates: tuple[tuple[str, str], ...]
    started_at: str
    steps: list[Step] = field(default_factory=list)
    pending_gate: PendingGate | None = None
    turn: Turn | None = None  # a model turn that has not become a Step yet (paused at a gate)
    call_decisions: dict[str, bool] = field(default_factory=dict)  # tool call id -> approved?
    gate_decisions: dict[str, bool] = field(default_factory=dict)
    decision_notes: dict[str, str] = field(default_factory=dict)  # gate kind or tool call id -> human note
    gate_count: int = 0  # gate kind (before first step) -> approved?
    handoff: JsonDict | None = None
    stopped: StopReason | None = None
    stop_detail: str = ""
    compacted_upto: int = -1
    denials: int = 0
    _new_events: list[RunEvent] = field(default_factory=list, repr=False)

    # ---- construction -------------------------------------------------------------------------

    @staticmethod
    def start(
        *,
        run_id: RunId,
        ticket_id: TicketId,
        flow: str,
        skill: str,
        role: str,
        system: str,
        prompt: str,
        tools: Iterable[str],
        max_steps: int,
        token_limit: int,
        dry_run: bool,
        gates: Iterable[tuple[str, str]] = (),
        at: str,
    ) -> Run:
        if max_steps <= 0:
            raise DomainError("max_steps harus lebih dari 0")
        TokenBudget(token_limit)  # validates
        event = RunStarted(
            run_id=run_id.value,
            ticket_id=ticket_id.value,
            flow=flow,
            skill=skill,
            role=role,
            system=system,
            prompt=prompt,
            tools=tuple(tools),
            max_steps=max_steps,
            token_limit=token_limit,
            dry_run=dry_run,
            gates=tuple((k, r) for k, r in gates),
            at=at,
        )
        run = Run._from_started(event)
        run._new_events.append(event)
        return run

    @staticmethod
    def replay(events: Iterable[RunEvent]) -> Run:
        iterator = iter(events)
        first = next(iterator, None)
        if not isinstance(first, RunStarted):
            raise DomainError("log run harus diawali RunStarted")
        run = Run._from_started(first)
        for event in iterator:
            run._apply(event)
        return run

    @staticmethod
    def _from_started(e: RunStarted) -> Run:
        return Run(
            id=RunId(e.run_id),
            ticket_id=TicketId(e.ticket_id),
            flow=e.flow,
            skill=e.skill,
            role=e.role,
            system=e.system,
            prompt=e.prompt,
            tools=tuple(e.tools),
            max_steps=e.max_steps,
            budget=TokenBudget(e.token_limit),
            dry_run=e.dry_run,
            required_gates=tuple((str(k), str(r)) for k, r in e.gates),
            started_at=e.at,
        )

    # ---- queries ------------------------------------------------------------------------------

    @property
    def is_stopped(self) -> bool:
        """True once the run reached a final stop reason. A pending gate is a pause, not a stop."""
        return self.stopped is not None

    @property
    def stop_reason(self) -> StopReason | None:
        if self.stopped is not None:
            return self.stopped
        return StopReason.GATE_PENDING if self.pending_gate is not None else None

    @property
    def total_tokens(self) -> int:
        return self.budget.used

    def limit_reached(self) -> StopReason | None:
        if len(self.steps) >= self.max_steps:
            return StopReason.MAX_STEPS
        if self.budget.exhausted:
            return StopReason.TOKEN_BUDGET
        return None

    def next_required_gate(self) -> tuple[str, str] | None:
        """The next gate that must be decided before the first step, if any."""
        for kind, reason in self.required_gates:
            if kind not in self.gate_decisions:
                return kind, reason
        return None

    def rejected_required_gate(self) -> str | None:
        for kind, approved in self.gate_decisions.items():
            if not approved:
                return kind
        return None

    def pull_events(self) -> list[RunEvent]:
        events, self._new_events = self._new_events, []
        return events

    # ---- commands -----------------------------------------------------------------------------

    def add_step(self, turn: Turn, *, feedback: str = "", duration_ms: int = 0, at: str) -> Step:
        self._ensure_running("menambah Step")
        if self.pending_gate is not None:
            raise DomainError("Run sedang menunggu Gate: tidak bisa menambah Step")
        if turn.remaining_calls():
            raise DomainError("setiap ToolCall harus punya ToolResult sebelum Step dicatat")
        known = {c.id for c in turn.tool_calls}
        if any(r.call_id not in known for r in turn.tool_results):
            raise DomainError("ToolResult tanpa ToolCall yang cocok")
        self._record(
            StepCompleted(
                run_id=self.id.value,
                index=len(self.steps),
                text=turn.text,
                tool_calls=tuple(c.to_dict() for c in turn.tool_calls),
                tool_results=tuple(r.to_dict() for r in turn.tool_results),
                feedback=feedback,
                input_tokens=turn.input_tokens,
                output_tokens=turn.output_tokens,
                duration_ms=duration_ms,
                at=at,
                provider_content=turn.provider_content,
            )
        )
        return self.steps[-1]

    def request_gate(
        self, *, gate_id: str, kind: str, reason: str, at: str, turn: Turn | None = None, call_id: str | None = None
    ) -> None:
        self._ensure_running("meminta Gate")
        if self.pending_gate is not None:
            raise DomainError("sudah ada Gate yang menunggu keputusan")
        if (turn is None) != (call_id is None):
            raise DomainError("Gate untuk ToolCall butuh giliran model dan id panggilannya")
        if turn is not None and call_id not in {c.id for c in turn.remaining_calls()}:
            raise DomainError("Gate menunjuk ToolCall yang tidak sedang menunggu")
        self._record(
            GateRequested(
                run_id=self.id.value,
                gate_id=gate_id,
                kind=kind,
                reason=reason,
                call_id=call_id,
                turn=turn.to_dict() if turn is not None else None,
                at=at,
            )
        )

    def approve_gate(self, gate_id: str, *, by: str, note: str = "", at: str) -> None:
        self._decide(gate_id, by)
        self._record(GateApproved(self.id.value, gate_id, by.strip(), note, at))

    def reject_gate(self, gate_id: str, *, by: str, note: str = "", at: str) -> None:
        self._decide(gate_id, by)
        self._record(GateRejected(self.id.value, gate_id, by.strip(), note, at))

    def record_compaction(self, *, upto_step: int, dropped: int, at: str) -> None:
        self._ensure_running("memadatkan konteks")
        if upto_step <= self.compacted_upto or upto_step >= len(self.steps):
            raise DomainError("batas pemadatan harus maju dan menunjuk Step yang ada")
        self._record(ContextCompacted(self.id.value, upto_step, dropped, at))

    def produce_handoff(self, handoff: Mapping[str, Any], *, at: str) -> None:
        self._ensure_running("menghasilkan Handoff")
        if self.handoff is not None:
            raise DomainError("Run sudah punya Handoff")
        self._record(HandoffProduced(self.id.value, dict(handoff), at))

    def complete(self, *, at: str) -> None:
        self._ensure_running("menyelesaikan Run")
        if self.pending_gate is not None:
            raise DomainError("Run tidak bisa selesai selama Gate menunggu keputusan")
        if self.handoff is None:
            raise DomainError("Run tidak bisa selesai tanpa Handoff")
        self._record(RunCompleted(self.id.value, len(self.steps), self.total_tokens, at))

    def fail(self, reason: StopReason, detail: str, *, at: str) -> None:
        self._ensure_running("menggagalkan Run")
        if reason not in _FAILURES:
            raise DomainError(f"{reason.value} bukan alasan gagal")
        self._record(RunFailed(self.id.value, reason.value, detail, at))

    # ---- internals ----------------------------------------------------------------------------

    def _ensure_running(self, action: str) -> None:
        if self.stopped is not None:
            raise DomainError(f"Run sudah berhenti ({self.stopped.value}): tidak bisa {action}")

    def _decide(self, gate_id: str, by: str) -> None:
        self._ensure_running("memutuskan Gate")
        if self.pending_gate is None:
            raise DomainError("tidak ada Gate yang menunggu keputusan")
        if self.pending_gate.gate_id != gate_id:
            raise DomainError(f"Gate {gate_id} bukan Gate yang sedang menunggu ({self.pending_gate.gate_id})")
        if not by.strip():
            raise DomainError("keputusan Gate harus menyebut siapa manusianya")

    def _record(self, event: RunEvent) -> None:
        self._apply(event)
        self._new_events.append(event)

    def _apply(self, event: RunEvent) -> None:
        match event:
            case RunStarted():
                raise DomainError("RunStarted hanya boleh sekali, di awal log")
            case StepCompleted():
                results = tuple(ToolResult.from_dict(r) for r in event.tool_results)
                self.steps.append(
                    Step(
                        index=event.index,
                        text=event.text,
                        tool_calls=tuple(ToolCall.from_dict(c) for c in event.tool_calls),
                        tool_results=results,
                        feedback=event.feedback,
                        input_tokens=event.input_tokens,
                        output_tokens=event.output_tokens,
                        duration_ms=event.duration_ms,
                        at=event.at,
                        provider_content=tuple(event.provider_content),
                    )
                )
                self.budget = self.budget.spend(event.input_tokens + event.output_tokens)
                self.turn = None
                self.denials = sum(1 for s in self.steps for r in s.tool_results if r.denied and not r.by_human)
            case GateRequested():
                self.pending_gate = PendingGate(event.gate_id, event.kind, event.reason, event.call_id, event.at)
                self.turn = Turn.from_dict(event.turn) if event.turn is not None else None
                self.gate_count += 1
            case GateApproved() | GateRejected():
                gate = self.pending_gate
                if gate is None:
                    raise DomainError("keputusan Gate tanpa Gate yang menunggu")
                approved = isinstance(event, GateApproved)
                if gate.call_id is None:
                    self.gate_decisions[gate.kind] = approved
                else:
                    self.call_decisions[gate.call_id] = approved
                if event.note:
                    self.decision_notes[gate.call_id or gate.kind] = event.note
                self.pending_gate = None
            case HandoffProduced():
                self.handoff = dict(event.handoff)
            case RunCompleted():
                self.stopped = StopReason.COMPLETED
            case RunFailed():
                self.stopped = StopReason(event.stop_reason)
                self.stop_detail = event.detail
            case ContextCompacted():
                self.compacted_upto = event.upto_step
