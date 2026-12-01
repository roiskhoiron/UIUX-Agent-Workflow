"""Use case: run one ticket through a skill flow. Epic -> ticket -> role dispatch, step by step."""

from __future__ import annotations

from dataclasses import dataclass, field

from agent.shared.kernel import DomainError, TicketId
from agent.workflow.application.context import build_prompt, build_system
from agent.workflow.application.ports import (
    Catalog,
    DispatchResult,
    DocsPlatformPort,
    EpicRepository,
    OrchestrationSettings,
    RoleAssignment,
    RoleDispatchPort,
    RunIdGenerator,
    TicketPlatformPort,
)
from agent.workflow.domain.model import (
    Epic,
    FlowState,
    FlowStep,
    Handoff,
    HandoffStatus,
    SkillFlow,
    Ticket,
    TicketSize,
    TicketStatus,
)


@dataclass
class StepRecord:
    skill: str
    role: str
    run_id: str
    outcome: str  # selesai | butuh_jawaban | gagal | gate | interrupted


@dataclass
class TicketReport:
    ticket_id: str
    epic_id: str
    flow: str
    state: str
    position: int
    total_steps: int
    steps: list[StepRecord] = field(default_factory=list)
    gate_id: str = ""
    gate_kind: str = ""
    gate_reason: str = ""
    gate_run: str = ""
    failure: str = ""

    @property
    def waiting(self) -> bool:
        return self.state == FlowState.WAITING_GATE.value


class RunTicket:
    def __init__(
        self,
        catalog: Catalog,
        epics: EpicRepository,
        tickets: TicketPlatformPort,
        docs: DocsPlatformPort,
        dispatcher: RoleDispatchPort,
        ids: RunIdGenerator,
        settings: OrchestrationSettings,
    ) -> None:
        self._catalog, self._epics, self._tickets, self._docs = catalog, epics, tickets, docs
        self._dispatcher, self._ids, self._settings = dispatcher, ids, settings

    def execute(
        self, ticket_id: str, flow_name: str, *, epic_id: str | None = None, dry_run: bool = True
    ) -> TicketReport:
        """Start the flow, or continue it where it stopped (after a gate decision or an interruption)."""
        flow = self._catalog.flow(flow_name)
        tid = TicketId(ticket_id)
        epic = self._epic(epic_id or f"tiket-{ticket_id}", tid)
        ticket = epic.ticket(tid)
        ticket.start_flow(flow.name, dry_run=dry_run)
        report = TicketReport(ticket_id, epic.id, flow.name, "", 0, 0)

        while True:
            steps = flow.steps_for(self._size(ticket))
            if ticket.position >= len(steps):
                ticket.complete_flow()
                self._refresh_status(ticket)
                break
            step = steps[ticket.position]
            result = self._run_step(epic, ticket, flow, step, dry_run)
            proceed = self._absorb(ticket, step, result, report, dry_run)
            self._epics.save(epic)
            if not proceed:
                break

        self._epics.save(epic)
        report.state = (ticket.flow_state or FlowState.FAILED).value
        report.position, report.failure = ticket.position, ticket.failure
        report.total_steps = len(flow.steps_for(self._size(ticket)))
        return report

    # ---- one step -----------------------------------------------------------------------------

    def _run_step(self, epic: Epic, ticket: Ticket, flow: SkillFlow, step: FlowStep, dry_run: bool) -> DispatchResult:
        if ticket.current_run is not None:  # a run of this step exists: continue it instead of starting over
            return self._dispatcher.resume(ticket.current_run)
        role, skill = self._catalog.roles[step.role], self._catalog.skills[step.skill]
        size = self._size(ticket)
        gates = [(g.kind, g.reason) for g in step.gates if g.applies_to(size)]
        escalation = ""
        if ticket.open_questions:
            gates.append(("pertanyaan", " | ".join(ticket.open_questions)))
        elif ticket.attempts > self._settings.retry_limit:
            escalation = ticket.failure or "langkah gagal berulang"
            gates.append(("eskalasi", f"langkah {step.skill} gagal {ticket.attempts} kali: {escalation}"))
        snapshot = self._tickets.read(ticket.id)
        run_id = self._ids.next(ticket.id.value, step.skill)
        ticket.begin_run(run_id)
        self._epics.save(epic)  # the run id is on record before the run starts, so a crash can be resumed
        return self._dispatcher.dispatch(
            RoleAssignment(
                run_id=run_id,
                ticket_id=ticket.id.value,
                flow=flow.name,
                skill=skill.name,
                role=role.id,
                system=build_system(role, skill, flow, self._settings, dry_run=dry_run),
                prompt=build_prompt(ticket, snapshot, flow, skill, escalation=escalation),
                gates=tuple(gates),
                dry_run=dry_run,
            )
        )

    def _absorb(
        self, ticket: Ticket, step: FlowStep, result: DispatchResult, report: TicketReport, dry_run: bool
    ) -> bool:
        """Apply the result of a run to the ticket. Returns True when the flow should go on."""
        record = StepRecord(step.skill, step.role, result.run_id, result.state)
        report.steps.append(record)
        if result.state == "gate":
            ticket.wait_at(result.gate_id)
            report.gate_id, report.gate_kind = result.gate_id, result.gate_kind
            report.gate_reason, report.gate_run = result.gate_reason, result.run_id
            return False
        ticket.gates_decided()  # the run moved on, so its gate was decided
        if result.state == "interrupted":
            return False
        if result.gate_rejected:
            ticket.fail_flow(f"Gate ditolak manusia pada langkah {step.skill}: {result.detail}")
            return False
        if result.state == "handoff" and result.handoff is not None:
            inputs = tuple(h.skill for h in ticket.handoffs)
            try:
                handoff = Handoff.from_payload(result.handoff, skill=step.skill, role=step.role, inputs=inputs)
            except DomainError as error:
                ticket.record_failed_attempt(f"handoff tidak valid: {error}")
                record.outcome = "gagal"
                return True
            record.outcome = handoff.status.value
            if handoff.status is HandoffStatus.SELESAI:
                try:
                    ticket.record_handoff(handoff)
                except DomainError as error:  # e.g. an unknown ticket size in outputs.ukuran
                    ticket.record_failed_attempt(f"handoff ditolak: {error}")
                    record.outcome = "gagal"
                    return True
                if not dry_run:
                    self._docs.publish(ticket.id, f"handoff/{ticket.position:02d}-{step.skill}.json", _json(handoff))
                return True
            if handoff.status is HandoffStatus.BUTUH_JAWABAN:
                ticket.ask(handoff.questions)  # the step runs again, behind a gate that carries the questions
                return True
            ticket.record_failed_attempt(handoff.summary)
            return True
        record.outcome = "gagal"
        ticket.record_failed_attempt(f"{result.stop_reason}: {result.detail}")
        return True  # try again; past the retry limit the next run waits at an escalation gate

    # ---- helpers ------------------------------------------------------------------------------

    def _epic(self, epic_id: str, ticket_id: TicketId) -> Epic:
        epic = self._epics.get(epic_id) or Epic(epic_id, f"Tiket {ticket_id}")
        if not epic.has_ticket(ticket_id):
            snapshot = self._tickets.read(ticket_id)
            ticket = Ticket(ticket_id, snapshot.title, snapshot.body, _status(snapshot.status))
            if snapshot.size:
                ticket.set_size(snapshot.size)
            epic.add_ticket(ticket)
        return epic

    def _size(self, ticket: Ticket) -> TicketSize:
        return ticket.size or TicketSize(self._settings.default_size)

    def _refresh_status(self, ticket: Ticket) -> None:
        """Roles move the ticket through the ticket tool; mirror what the platform now says."""
        status = _status(self._tickets.read(ticket.id).status)
        if status is not TicketStatus.DONE:
            ticket.move_to(status)


def _status(value: str) -> TicketStatus:
    try:
        return TicketStatus(value)
    except ValueError:
        return TicketStatus.TODO


def _json(handoff: Handoff) -> str:
    import json

    return json.dumps(handoff.to_dict(), ensure_ascii=False, indent=2) + "\n"
