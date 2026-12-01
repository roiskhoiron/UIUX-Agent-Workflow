"""Use cases: a human approves or rejects a gate. The runtime never decides a gate itself."""

from __future__ import annotations

from agent.governance.application.ports import GateLedgerPort
from agent.governance.domain.gate import Approval, Gate
from agent.shared.kernel import Clock, DomainError


class _DecideGate:
    def __init__(self, ledger: GateLedgerPort, clock: Clock) -> None:
        self._ledger, self._clock = ledger, clock

    def _pending(self, run_id: str, gate_id: str | None) -> Gate:
        gate = self._ledger.pending(run_id)
        if gate is None:
            raise DomainError(f"run {run_id} tidak sedang menunggu Gate")
        if gate_id is not None and gate.id != gate_id:
            raise DomainError(f"Gate {gate_id} bukan Gate yang sedang menunggu di run {run_id} ({gate.id})")
        return gate


class ApproveGate(_DecideGate):
    def execute(self, run_id: str, *, by: str, note: str = "", gate_id: str | None = None) -> Gate:
        gate = self._pending(run_id, gate_id)
        gate.approve(Approval(by, self._clock.now(), note))
        self._ledger.record(gate)
        return gate


class RejectGate(_DecideGate):
    def execute(self, run_id: str, *, by: str, note: str = "", gate_id: str | None = None) -> Gate:
        gate = self._pending(run_id, gate_id)
        gate.reject(Approval(by, self._clock.now(), note))
        self._ledger.record(gate)
        return gate
