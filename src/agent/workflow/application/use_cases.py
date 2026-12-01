"""Use cases around RunTicket: RunEpic, ResumeRun, ValidateConfig."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from agent.shared.kernel import DomainError
from agent.workflow.application.ports import Catalog, EpicRepository, RoleDispatchPort, SpecSource
from agent.workflow.application.run_ticket import RunTicket, TicketReport


@dataclass
class EpicReport:
    epic_id: str
    flow: str
    tickets: list[TicketReport] = field(default_factory=list)

    @property
    def complete(self) -> bool:
        return bool(self.tickets) and all(t.state == "completed" for t in self.tickets)


class RunEpic:
    """Run a batch: each ticket goes through the flow in turn. A ticket that waits at a gate or fails
    does not hold the others back."""

    def __init__(self, run_ticket: RunTicket) -> None:
        self._run_ticket = run_ticket

    def execute(self, epic_id: str, ticket_ids: Sequence[str], flow: str, *, dry_run: bool = True) -> EpicReport:
        if not ticket_ids:
            raise DomainError("epic butuh minimal satu tiket")
        repeated = sorted({t for t in ticket_ids if list(ticket_ids).count(t) > 1})
        if repeated:
            raise DomainError(f"tiket disebut lebih dari sekali: {', '.join(repeated)}")
        report = EpicReport(epic_id, flow)
        for ticket_id in ticket_ids:
            report.tickets.append(self._run_ticket.execute(ticket_id, flow, epic_id=epic_id, dry_run=dry_run))
        return report


class ResumeRun:
    """Continue the ticket flow that owns a run: after a gate decision, or after an interruption."""

    def __init__(self, run_ticket: RunTicket, epics: EpicRepository, dispatcher: RoleDispatchPort) -> None:
        self._run_ticket, self._epics, self._dispatcher = run_ticket, epics, dispatcher

    def execute(self, run_id: str) -> TicketReport:
        epic = self._epics.find_by_run(run_id)
        if epic is None:
            raise DomainError(f"run {run_id} bukan run yang sedang berjalan di tiket mana pun")
        run = self._dispatcher.describe(run_id)
        return self._run_ticket.execute(run.ticket_id, run.flow, epic_id=epic.id, dry_run=run.dry_run)


Check = Callable[[Catalog], Sequence[str]]


class ValidateConfig:
    """Load the specs and the runtime configuration and report every problem, without running anything."""

    def __init__(self, source: SpecSource, checks: Sequence[Check] = ()) -> None:
        self._source, self._checks = source, checks

    def execute(self) -> tuple[Catalog, list[str]]:
        result = self._source.load()
        catalog, problems = result.catalog, list(result.problems)
        for flow in catalog.flows.values():
            for step in flow.steps:
                if step.skill not in catalog.skills:
                    problems.append(f"flow {flow.name}: skill '{step.skill}' tidak ada di spesifikasi")
                if step.role not in catalog.roles:
                    problems.append(
                        f"flow {flow.name}: langkah '{step.skill}' menunjuk peran '{step.role}' yang tidak ada"
                    )
        if not catalog.flows:
            problems.append("tidak ada skill flow yang termuat")
        for check in self._checks:
            problems.extend(check(catalog))
        return catalog, problems
