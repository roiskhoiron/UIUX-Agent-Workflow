"""In-memory adapters of the workflow ports, for tests and evals."""

from __future__ import annotations

import copy

from agent.shared.kernel import DomainError, TicketId
from agent.workflow.application.ports import TicketSnapshot
from agent.workflow.domain.model import Epic


class InMemoryEpicRepository:
    def __init__(self) -> None:
        self.epics: dict[str, Epic] = {}

    def get(self, epic_id: str) -> Epic | None:
        epic = self.epics.get(epic_id)
        return copy.deepcopy(epic) if epic else None

    def save(self, epic: Epic) -> None:
        self.epics[epic.id] = copy.deepcopy(epic)

    def find_by_run(self, run_id: str) -> Epic | None:
        for epic in self.epics.values():
            if any(t.current_run == run_id for t in epic.tickets):
                return copy.deepcopy(epic)
        return None

    def list_ids(self) -> list[str]:
        return sorted(self.epics)


class InMemoryTicketPlatform:
    def __init__(self, tickets: dict[str, TicketSnapshot] | None = None) -> None:
        self.tickets = dict(tickets or {})
        self.comments: list[tuple[str, str]] = []

    def read(self, ticket_id: TicketId) -> TicketSnapshot:
        if ticket_id.value not in self.tickets:
            raise DomainError(f"tiket {ticket_id} tidak ditemukan")
        return self.tickets[ticket_id.value]

    def update_status(self, ticket_id: TicketId, status: str) -> None:
        old = self.read(ticket_id)
        self.tickets[ticket_id.value] = TicketSnapshot(old.id, old.title, old.body, status, old.size, old.comments)

    def add_comment(self, ticket_id: TicketId, comment: str) -> None:
        self.comments.append((ticket_id.value, comment))


class InMemoryDocsPlatform:
    def __init__(self) -> None:
        self.documents: dict[str, str] = {}

    def publish(self, ticket_id: TicketId, name: str, content: str) -> str:
        key = f"{ticket_id}/{name}"
        self.documents[key] = content
        return key
