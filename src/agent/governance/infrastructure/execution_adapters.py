"""Adapters between governance and execution. Both directions go through application-level types."""

from __future__ import annotations

from agent.execution.application.ports import PolicyVerdict, ToolCall
from agent.execution.application.service import ExecutionService
from agent.governance.domain.gate import Gate, GateStatus
from agent.governance.domain.policy import Effect, PermissionPolicy
from agent.shared.kernel import DomainError


class GovernancePolicy:
    """Implements execution's PolicyPort with the PermissionPolicy."""

    def __init__(self, policy: PermissionPolicy) -> None:
        self._policy = policy

    def check(self, role: str, call: ToolCall) -> PolicyVerdict:
        decision = self._policy.evaluate(role, call.name, call.arguments)
        if decision.effect is Effect.ALLOW:
            return PolicyVerdict("allow")
        if decision.effect is Effect.DENY:
            return PolicyVerdict("deny", decision.reason)
        return PolicyVerdict("needs_approval", decision.reason, decision.gate_kind)


class ExecutionGateLedger:
    """Implements governance's GateLedgerPort on top of the run event log."""

    def __init__(self, execution: ExecutionService) -> None:
        self._execution = execution

    def pending(self, run_id: str) -> Gate | None:
        view = self._execution.outcome(run_id).pending_gate
        if view is None:
            return None
        return Gate(view.gate_id, view.run_id, view.ticket_id, view.kind, view.reason, view.requested_at)

    def record(self, gate: Gate) -> None:
        if gate.approval is None or gate.status is GateStatus.PENDING:
            raise DomainError("Gate belum diputuskan")
        self._execution.decide_gate(
            gate.run_id,
            gate.id,
            approved=gate.status is GateStatus.APPROVED,
            by=gate.approval.by,
            note=gate.approval.note,
        )
