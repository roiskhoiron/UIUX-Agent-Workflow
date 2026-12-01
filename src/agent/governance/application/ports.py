"""Ports of the governance context."""

from __future__ import annotations

from typing import Protocol

from agent.governance.domain.gate import Gate


class GateLedgerPort(Protocol):
    """Where gates are read from and decisions recorded. Gate state lives in the run's event log."""

    def pending(self, run_id: str) -> Gate | None: ...

    def record(self, gate: Gate) -> None: ...
