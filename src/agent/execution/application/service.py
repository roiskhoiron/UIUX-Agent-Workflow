"""Application facade of the execution context. Other contexts call this; they never touch Run."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from agent.execution.application.agent_loop import LoopDeps, run_agent_loop
from agent.execution.application.ports import RunEvent
from agent.execution.domain.model import Run
from agent.shared.kernel import DomainError, RunId, TicketId


@dataclass(frozen=True)
class StartRun:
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
    gates: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class GateView:
    gate_id: str
    run_id: str
    ticket_id: str
    kind: str
    reason: str
    requested_at: str
    call: Mapping[str, Any] | None = None  # the tool call waiting for approval, if any


@dataclass(frozen=True)
class RunOutcome:
    run_id: str
    ticket_id: str
    flow: str
    skill: str
    role: str
    dry_run: bool
    stop_reason: str | None  # None = interrupted before any stop reason; resume continues it
    detail: str
    handoff: Mapping[str, Any] | None
    pending_gate: GateView | None
    rejected_gate: str | None
    steps: int
    total_tokens: int


class ExecutionService:
    def __init__(self, deps: LoopDeps) -> None:
        self._deps = deps

    def start(self, command: StartRun) -> RunOutcome:
        if self._deps.runs.exists(RunId(command.run_id)):
            raise DomainError(f"run {command.run_id} sudah ada")
        run = Run.start(
            run_id=RunId(command.run_id),
            ticket_id=TicketId(command.ticket_id),
            flow=command.flow,
            skill=command.skill,
            role=command.role,
            system=command.system,
            prompt=command.prompt,
            tools=command.tools,
            max_steps=command.max_steps,
            token_limit=command.token_limit,
            dry_run=command.dry_run,
            gates=command.gates,
            at=self._deps.clock.now(),
        )
        return _outcome(run_agent_loop(run, self._deps))

    def resume(self, run_id: str) -> RunOutcome:
        """Continue from the last recorded event. A step that was interrupted is executed again."""
        return _outcome(run_agent_loop(self._load(run_id), self._deps))

    def outcome(self, run_id: str) -> RunOutcome:
        return _outcome(self._load(run_id))

    def decide_gate(self, run_id: str, gate_id: str, *, approved: bool, by: str, note: str = "") -> None:
        run = self._load(run_id)
        now = self._deps.clock.now()
        if approved:
            run.approve_gate(gate_id, by=by, note=note, at=now)
        else:
            run.reject_gate(gate_id, by=by, note=note, at=now)
        self._deps.runs.append(run.id, run.pull_events())

    def events(self, run_id: str) -> list[RunEvent]:
        return self._deps.runs.load(RunId(run_id))

    def run_ids(self) -> list[str]:
        return self._deps.runs.list_ids()

    def _load(self, run_id: str) -> Run:
        rid = RunId(run_id)
        if not self._deps.runs.exists(rid):
            raise DomainError(f"run {run_id} tidak ditemukan")
        return Run.replay(self._deps.runs.load(rid))


def _outcome(run: Run) -> RunOutcome:
    gate = run.pending_gate
    view = None
    if gate is not None:
        call = next((c.to_dict() for c in (run.turn.tool_calls if run.turn else ()) if c.id == gate.call_id), None)
        view = GateView(
            gate.gate_id, run.id.value, run.ticket_id.value, gate.kind, gate.reason, gate.requested_at, call
        )
    stop = run.stop_reason
    return RunOutcome(
        run_id=run.id.value,
        ticket_id=run.ticket_id.value,
        flow=run.flow,
        skill=run.skill,
        role=run.role,
        dry_run=run.dry_run,
        stop_reason=stop.value if stop else None,
        detail=run.stop_detail,
        handoff=run.handoff,
        pending_gate=view,
        rejected_gate=run.rejected_required_gate(),
        steps=len(run.steps),
        total_tokens=run.total_tokens,
    )
