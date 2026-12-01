"""Workflow domain (core): Epic, Ticket, Role, SkillFlow, Skill, Handoff. Pure: no I/O."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from agent.shared.kernel import DomainError, TicketId

_EPIC_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


class TicketStatus(StrEnum):
    TODO = "Todo"
    IN_PROGRESS = "In Progress"
    READY_TO_REVIEW = "Ready To Review"
    DONE = "Done"


class TicketSize(StrEnum):
    KECIL = "kecil"
    SEDANG = "sedang"
    BESAR = "besar"


class HandoffStatus(StrEnum):
    SELESAI = "selesai"
    BUTUH_JAWABAN = "butuh_jawaban"
    GAGAL = "gagal"


class FlowState(StrEnum):
    RUNNING = "running"
    WAITING_GATE = "waiting_gate"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True)
class Role:
    """Peran: who does the work. Instructions come from agents/<id>.md."""

    id: str
    name: str
    description: str
    instructions: str


@dataclass(frozen=True)
class Skill:
    """A UI/UX skill (own SKILL.md) or a shared step (one row in skillset.md)."""

    name: str
    description: str
    instructions: str
    shared: bool = False
    default_role: str | None = None


@dataclass(frozen=True)
class GateSpec:
    """A gate the flow requires before a step may start."""

    kind: str
    reason: str
    sizes: frozenset[TicketSize] | None = None  # None = every size

    def applies_to(self, size: TicketSize) -> bool:
        return self.sizes is None or size in self.sizes


@dataclass(frozen=True)
class FlowStep:
    skill: str
    role: str
    sizes: frozenset[TicketSize] | None = None  # None = runs for every size
    gates: tuple[GateSpec, ...] = ()

    def runs_for(self, size: TicketSize) -> bool:
        return self.sizes is None or size in self.sizes


@dataclass(frozen=True)
class SkillFlow:
    """One of the flow commands, with its internal skills in order."""

    name: str
    description: str
    sop: str
    steps: tuple[FlowStep, ...]

    def __post_init__(self) -> None:
        if not self.steps:
            raise DomainError(f"skill flow {self.name} tidak punya langkah")

    def steps_for(self, size: TicketSize) -> tuple[FlowStep, ...]:
        return tuple(s for s in self.steps if s.runs_for(size))


@dataclass(frozen=True)
class Handoff:
    """What a role hands to the next one when its step ends."""

    skill: str
    role: str
    status: HandoffStatus
    summary: str
    inputs: tuple[str, ...] = ()  # skills whose handoffs this step received
    outputs: Mapping[str, str] = field(default_factory=dict)
    artifacts: tuple[str, ...] = ()
    next_role: str | None = None
    questions: tuple[str, ...] = ()

    @staticmethod
    def from_payload(payload: Mapping[str, Any], *, skill: str, role: str, inputs: tuple[str, ...] = ()) -> Handoff:
        """Validate the JSON a role returned. Raises DomainError with a message the role can act on."""
        if not isinstance(payload, Mapping):
            raise DomainError("handoff harus berupa objek JSON")
        unknown = set(payload) - {"status", "summary", "outputs", "artifacts", "next_role", "questions"}
        if unknown:
            raise DomainError(f"kunci handoff tidak dikenal: {', '.join(sorted(unknown))}")
        try:
            status = HandoffStatus(str(payload.get("status", "")))
        except ValueError:
            allowed = ", ".join(s.value for s in HandoffStatus)
            raise DomainError(f"status handoff harus salah satu dari: {allowed}") from None
        summary = payload.get("summary")
        if not isinstance(summary, str) or not summary.strip():
            raise DomainError("handoff butuh 'summary' berupa teks yang tidak kosong")
        outputs = payload.get("outputs", {})
        if not isinstance(outputs, Mapping) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in outputs.items()
        ):
            raise DomainError("'outputs' harus objek dengan nilai teks")
        artifacts = _strings(payload.get("artifacts", []), "artifacts")
        questions = _strings(payload.get("questions", []), "questions")
        next_role = payload.get("next_role")
        if next_role is not None and not isinstance(next_role, str):
            raise DomainError("'next_role' harus teks atau null")
        if status is HandoffStatus.BUTUH_JAWABAN and not questions:
            raise DomainError("status butuh_jawaban harus menyertakan 'questions'")
        return Handoff(
            skill=skill,
            role=role,
            status=status,
            summary=summary.strip(),
            inputs=inputs,
            outputs=dict(outputs),
            artifacts=artifacts,
            next_role=next_role,
            questions=questions,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "skill": self.skill,
            "role": self.role,
            "status": self.status.value,
            "summary": self.summary,
            "inputs": list(self.inputs),
            "outputs": dict(self.outputs),
            "artifacts": list(self.artifacts),
            "next_role": self.next_role,
            "questions": list(self.questions),
        }

    @staticmethod
    def from_dict(data: Mapping[str, Any]) -> Handoff:
        return Handoff(
            skill=str(data["skill"]),
            role=str(data["role"]),
            status=HandoffStatus(str(data["status"])),
            summary=str(data["summary"]),
            inputs=tuple(data.get("inputs", ())),
            outputs=dict(data.get("outputs", {})),
            artifacts=tuple(data.get("artifacts", ())),
            next_role=data.get("next_role"),
            questions=tuple(data.get("questions", ())),
        )


def _strings(value: Any, name: str) -> tuple[str, ...]:
    if not isinstance(value, list | tuple) or not all(isinstance(v, str) for v in value):
        raise DomainError(f"'{name}' harus daftar teks")
    return tuple(value)


@dataclass
class Ticket:
    """Tiket desain. Entity inside the Epic aggregate; tracks where it is in a skill flow."""

    id: TicketId
    title: str
    body: str = ""
    status: TicketStatus = TicketStatus.TODO
    size: TicketSize | None = None
    flow: str | None = None
    flow_state: FlowState | None = None
    position: int = 0  # index of the next step among the steps that run for this ticket's size
    attempts: int = 0  # failed attempts of the current step
    current_run: str | None = None
    handoffs: list[Handoff] = field(default_factory=list)
    pending_gates: set[str] = field(default_factory=set)
    open_questions: list[str] = field(default_factory=list)  # asked by a role, waiting for a human
    failure: str = ""
    dry_run: bool | None = None  # mode of the flow in progress; one flow never mixes dry-run and real writes

    def start_flow(self, flow: str, *, dry_run: bool = True) -> None:
        active = self.flow_state in (FlowState.RUNNING, FlowState.WAITING_GATE)
        if active and self.flow != flow:
            raise DomainError(f"tiket {self.id} masih menjalankan flow {self.flow}")
        if active:  # resuming the same flow
            if self.dry_run is not None and self.dry_run != dry_run:
                mode = "dry-run" if self.dry_run else "execute"
                raise DomainError(
                    f"flow {flow} tiket {self.id} sedang berjalan dalam mode {mode}: lanjutkan dengan mode yang sama"
                )
            return
        self.flow, self.flow_state, self.dry_run = flow, FlowState.RUNNING, dry_run
        self.position, self.attempts, self.current_run, self.failure = 0, 0, None, ""
        self.handoffs, self.open_questions, self.pending_gates = [], [], set()

    def begin_run(self, run_id: str) -> None:
        self._ensure_flow_active()
        self.current_run = run_id

    def open_gate(self, gate_id: str) -> None:
        self._ensure_flow_active()
        self.pending_gates.add(gate_id)
        self.flow_state = FlowState.WAITING_GATE

    def wait_at(self, gate_id: str) -> None:
        """The current run waits at this gate. A run waits at one gate at a time, so earlier ones are decided."""
        self._ensure_flow_active()
        self.pending_gates = {gate_id}
        self.flow_state = FlowState.WAITING_GATE

    def gates_decided(self) -> None:
        self.pending_gates = set()
        if self.flow_state is FlowState.WAITING_GATE:
            self.flow_state = FlowState.RUNNING

    def close_gate(self, gate_id: str) -> None:
        if gate_id not in self.pending_gates:
            raise DomainError(f"Gate {gate_id} tidak sedang menunggu di tiket {self.id}")
        self.pending_gates.discard(gate_id)
        if not self.pending_gates and self.flow_state is FlowState.WAITING_GATE:
            self.flow_state = FlowState.RUNNING

    def record_handoff(self, handoff: Handoff) -> None:
        """A step ended well: keep its handoff and move to the next step."""
        self._ensure_flow_active()
        if self.pending_gates:
            raise DomainError("tiket tidak bisa maju selama ada Gate yang menunggu keputusan")
        if handoff.status is not HandoffStatus.SELESAI:
            raise DomainError("hanya handoff berstatus selesai yang memajukan tiket")
        size = handoff.outputs.get("ukuran")
        new_size = _size(size) if size else None  # checked before anything changes: all or nothing
        self.handoffs.append(handoff)
        self.position += 1
        self.attempts = 0
        self.current_run = None
        self.open_questions = []
        self.failure = ""
        if new_size is not None:
            self.size = new_size

    def record_failed_attempt(self, reason: str = "") -> int:
        self._ensure_flow_active()
        self.attempts += 1
        self.current_run = None
        self.failure = reason
        return self.attempts

    def ask(self, questions: tuple[str, ...]) -> None:
        """A role could not go on without a human answer. The step is run again behind a gate."""
        self._ensure_flow_active()
        if not questions:
            raise DomainError("pertanyaan kosong")
        self.open_questions = list(questions)
        self.current_run = None

    def reset_attempts(self) -> None:
        self.attempts = 0

    def set_size(self, value: str) -> None:
        self.size = _size(value)

    def complete_flow(self) -> None:
        self._ensure_flow_active()
        if self.pending_gates:
            raise DomainError("flow tidak bisa selesai selama ada Gate yang menunggu keputusan")
        self.flow_state, self.current_run = FlowState.COMPLETED, None

    def fail_flow(self, reason: str) -> None:
        self.flow_state, self.failure, self.current_run = FlowState.FAILED, reason, None

    def move_to(self, status: TicketStatus) -> None:
        """Status change by an agent. Agents never set Done."""
        if status is TicketStatus.DONE:
            raise DomainError("agen tidak boleh memindah tiket ke Done: Done hanya oleh manusia")
        self.status = status

    def mark_done(self) -> None:
        """Status change by a human."""
        if self.pending_gates:
            raise DomainError("tiket tidak bisa Done selama ada Gate yang menunggu keputusan")
        self.status = TicketStatus.DONE

    def _ensure_flow_active(self) -> None:
        if self.flow is None or self.flow_state not in (FlowState.RUNNING, FlowState.WAITING_GATE):
            raise DomainError(f"tiket {self.id} tidak sedang menjalankan flow")


def _size(value: str) -> TicketSize:
    try:
        return TicketSize(value.strip().lower())
    except ValueError:
        allowed = ", ".join(s.value for s in TicketSize)
        raise DomainError(f"ukuran tiket harus salah satu dari: {allowed} (dapat: {value!r})") from None


@dataclass
class Epic:
    """Aggregate root. In the specs this is a batch: tickets planned and run together."""

    id: str
    title: str
    tickets: list[Ticket] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not _EPIC_ID.match(self.id):
            raise DomainError(f"id epic tidak sah: {self.id!r} (huruf, angka, titik, garis bawah, tanda hubung)")
        ids = [t.id for t in self.tickets]
        if len(ids) != len(set(ids)):
            raise DomainError("epic memuat tiket yang sama dua kali")

    def add_ticket(self, ticket: Ticket) -> None:
        if any(t.id == ticket.id for t in self.tickets):
            raise DomainError(f"tiket {ticket.id} sudah ada di epic {self.id}")
        self.tickets.append(ticket)

    def ticket(self, ticket_id: TicketId) -> Ticket:
        for t in self.tickets:
            if t.id == ticket_id:
                return t
        raise DomainError(f"tiket {ticket_id} tidak ada di epic {self.id}")

    def has_ticket(self, ticket_id: TicketId) -> bool:
        return any(t.id == ticket_id for t in self.tickets)

    @property
    def is_complete(self) -> bool:
        return bool(self.tickets) and all(t.flow_state is FlowState.COMPLETED for t in self.tickets)

    @property
    def pending_gates(self) -> set[str]:
        return {g for t in self.tickets for g in t.pending_gates}
