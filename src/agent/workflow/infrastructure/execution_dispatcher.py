"""Adapter: the workflow context hands a role assignment to the execution context."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import replace
from itertools import count

from agent.execution.application.ports import OutputCheck
from agent.execution.application.service import ExecutionService, RunOutcome, StartRun
from agent.shared.kernel import Clock, DomainError
from agent.workflow.application.context import parse_handoff
from agent.workflow.application.ports import DispatchResult, RoleAssignment


def handoff_contract(text: str) -> OutputCheck:
    """Execution's OutputContract, implemented with the workflow's Handoff schema."""
    try:
        return OutputCheck(payload=parse_handoff(text))
    except DomainError as error:
        return OutputCheck(error=str(error))


class ExecutionDispatcher:
    def __init__(
        self,
        execution: ExecutionService,
        tools_for: Callable[[str], Iterable[str]],
        *,
        max_steps: int,
        token_budget: int,
    ) -> None:
        self._execution, self._tools_for = execution, tools_for
        self._max_steps, self._token_budget = max_steps, token_budget

    def dispatch(self, assignment: RoleAssignment) -> DispatchResult:
        return _result(
            self._execution.start(
                StartRun(
                    run_id=assignment.run_id,
                    ticket_id=assignment.ticket_id,
                    flow=assignment.flow,
                    skill=assignment.skill,
                    role=assignment.role,
                    system=assignment.system,
                    prompt=assignment.prompt,
                    tools=tuple(sorted(self._tools_for(assignment.role))),
                    max_steps=self._max_steps,
                    token_limit=self._token_budget,
                    dry_run=assignment.dry_run,
                    gates=assignment.gates,
                )
            )
        )

    def resume(self, run_id: str) -> DispatchResult:
        return _result(self._execution.resume(run_id))

    def describe(self, run_id: str) -> DispatchResult:
        return _result(self._execution.outcome(run_id))


def _result(outcome: RunOutcome) -> DispatchResult:
    base = DispatchResult(
        run_id=outcome.run_id,
        state="interrupted",
        ticket_id=outcome.ticket_id,
        flow=outcome.flow,
        dry_run=outcome.dry_run,
    )
    gate = outcome.pending_gate
    if gate is not None:
        return replace(base, state="gate", gate_id=gate.gate_id, gate_kind=gate.kind, gate_reason=gate.reason)
    if outcome.stop_reason is None:
        return base
    if outcome.stop_reason == "completed":
        return replace(base, state="handoff", handoff=outcome.handoff, stop_reason="completed")
    return replace(
        base,
        state="failed",
        stop_reason=outcome.stop_reason,
        detail=outcome.detail,
        gate_rejected=outcome.rejected_gate is not None,
    )


class SequentialRunIds:
    """Run ids that sort by creation: <KODE>-<skill>-<timestamp>-<n>. Never reuses an id that already has a log."""

    def __init__(self, clock: Clock, exists: Callable[[str], bool] = lambda _run_id: False) -> None:
        self._clock, self._exists, self._counter = clock, exists, count(1)

    def next(self, ticket_id: str, skill: str) -> str:
        stamp = "".join(ch for ch in self._clock.now() if ch.isdigit())[:14]
        while True:
            run_id = f"{ticket_id}-{skill}-{stamp}-{next(self._counter)}"
            if not self._exists(run_id):
                return run_id
