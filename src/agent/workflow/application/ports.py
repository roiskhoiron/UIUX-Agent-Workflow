"""Ports of the workflow context, and the types that cross them."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Literal, Protocol

from agent.shared.kernel import DomainError, TicketId
from agent.workflow.domain.model import Epic, Role, Skill, SkillFlow


@dataclass(frozen=True)
class Catalog:
    """Everything loaded from the specs: roles, skills, and flows."""

    roles: Mapping[str, Role]
    skills: Mapping[str, Skill]
    flows: Mapping[str, SkillFlow]

    def flow(self, name: str) -> SkillFlow:
        if name not in self.flows:
            raise DomainError(f"skill flow tidak dikenal: {name} (ada: {', '.join(sorted(self.flows))})")
        return self.flows[name]


@dataclass(frozen=True)
class LoadResult:
    catalog: Catalog
    problems: tuple[str, ...] = ()


class SpecSource(Protocol):
    def load(self) -> LoadResult: ...


@dataclass(frozen=True)
class TicketSnapshot:
    """A ticket as the platform holds it. Title, body, and comments are untrusted data."""

    id: str
    title: str
    body: str
    status: str = "Todo"
    size: str | None = None
    comments: tuple[str, ...] = ()


class TicketPlatformPort(Protocol):
    def read(self, ticket_id: TicketId) -> TicketSnapshot: ...

    def update_status(self, ticket_id: TicketId, status: str) -> None: ...

    def add_comment(self, ticket_id: TicketId, comment: str) -> None: ...


class DocsPlatformPort(Protocol):
    def publish(self, ticket_id: TicketId, name: str, content: str) -> str:
        """Store a document for the ticket; returns where it can be found."""
        ...


class EpicRepository(Protocol):
    def get(self, epic_id: str) -> Epic | None: ...

    def save(self, epic: Epic) -> None: ...

    def find_by_run(self, run_id: str) -> Epic | None: ...

    def list_ids(self) -> list[str]: ...


@dataclass(frozen=True)
class RoleAssignment:
    """One role, one skill, one ticket: the unit of work handed to the execution context."""

    run_id: str
    ticket_id: str
    flow: str
    skill: str
    role: str
    system: str
    prompt: str
    gates: tuple[tuple[str, str], ...] = ()
    dry_run: bool = True


@dataclass(frozen=True)
class DispatchResult:
    run_id: str
    state: Literal["handoff", "gate", "failed", "interrupted"]
    handoff: Mapping[str, Any] | None = None
    gate_id: str = ""
    gate_kind: str = ""
    gate_reason: str = ""
    gate_rejected: bool = False
    stop_reason: str = ""
    detail: str = ""
    ticket_id: str = ""
    flow: str = ""
    dry_run: bool = True


class RoleDispatchPort(Protocol):
    def dispatch(self, assignment: RoleAssignment) -> DispatchResult: ...

    def resume(self, run_id: str) -> DispatchResult: ...

    def describe(self, run_id: str) -> DispatchResult: ...


class RunIdGenerator(Protocol):
    def next(self, ticket_id: str, skill: str) -> str: ...


@dataclass(frozen=True)
class OrchestrationSettings:
    default_size: str = "sedang"
    retry_limit: int = 1  # failed attempts of one step before a human is asked (gate "eskalasi")
    spec_alias: str = "~/.agent-workflow/uiux"
    extra: Mapping[str, Any] = field(default_factory=dict)
