"""Governance domain: a Gate pauses work until a human decides."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from agent.shared.kernel import DomainError


class GateStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass(frozen=True)
class Approval:
    """A human decision. The runtime never decides a gate on its own."""

    by: str
    at: str
    note: str = ""

    def __post_init__(self) -> None:
        if not self.by.strip():
            raise DomainError("keputusan Gate harus menyebut siapa manusianya")


@dataclass
class Gate:
    id: str
    run_id: str
    ticket_id: str
    kind: str
    reason: str
    requested_at: str
    status: GateStatus = GateStatus.PENDING
    approval: Approval | None = None

    def approve(self, approval: Approval) -> None:
        self._ensure_pending()
        self.status, self.approval = GateStatus.APPROVED, approval

    def reject(self, approval: Approval) -> None:
        self._ensure_pending()
        self.status, self.approval = GateStatus.REJECTED, approval

    def _ensure_pending(self) -> None:
        if self.status is not GateStatus.PENDING:
            raise DomainError(f"Gate {self.id} sudah diputuskan ({self.status.value})")
