"""Run aggregate invariants. Pure: no network, no filesystem, no model."""

import pytest

from agent.execution.domain.events import GateRequested, RunCompleted, RunStarted, StepCompleted
from agent.execution.domain.model import Run, StopReason, TokenBudget, ToolCall, ToolResult, Turn
from agent.shared.kernel import DomainError, RunId, TicketId

AT = "2026-01-01T00:00:00+00:00"


def start(**over):
    args = dict(
        run_id=RunId("run-1"),
        ticket_id=TicketId("UX-1"),
        flow="develop-tiket",
        skill="wire-states",
        role="prototyper",
        system="sys",
        prompt="kerjakan",
        tools=("read_file",),
        max_steps=3,
        token_limit=100,
        dry_run=True,
        at=AT,
    )
    args.update(over)
    return Run.start(**args)


def turn_with_call(call_id="c1"):
    call = ToolCall(call_id, "read_file", {"path": "a.txt"})
    return Turn("baca", (call,), (ToolResult(call_id, "isi"),), 10, 5)


def test_start_records_run_started():
    run = start()
    events = run.pull_events()
    assert [type(e) for e in events] == [RunStarted]
    assert run.stop_reason is None and not run.is_stopped
    assert run.pull_events() == []


def test_add_step_spends_budget_and_numbers_steps():
    run = start()
    run.add_step(turn_with_call(), at=AT)
    run.add_step(Turn("lagi", input_tokens=1, output_tokens=1), at=AT)
    assert [s.index for s in run.steps] == [0, 1]
    assert run.total_tokens == 17


def test_cannot_add_step_after_run_stopped():
    run = start()
    run.fail(StopReason.FATAL_ERROR, "rusak", at=AT)
    with pytest.raises(DomainError, match="sudah berhenti"):
        run.add_step(Turn("x"), at=AT)


def test_cannot_add_step_after_completion():
    run = start()
    run.produce_handoff({"status": "selesai"}, at=AT)
    run.complete(at=AT)
    assert run.stop_reason is StopReason.COMPLETED
    with pytest.raises(DomainError):
        run.add_step(Turn("x"), at=AT)


def test_step_needs_a_result_for_every_tool_call():
    run = start()
    with pytest.raises(DomainError, match="ToolResult"):
        run.add_step(Turn("x", (ToolCall("c1", "read_file", {}),)), at=AT)
    with pytest.raises(DomainError, match="tanpa ToolCall"):
        run.add_step(Turn("x", (), (ToolResult("hantu", "?"),)), at=AT)


def test_cannot_complete_without_handoff_or_twice():
    run = start()
    with pytest.raises(DomainError, match="tanpa Handoff"):
        run.complete(at=AT)
    run.produce_handoff({"status": "selesai"}, at=AT)
    with pytest.raises(DomainError, match="sudah punya Handoff"):
        run.produce_handoff({"status": "selesai"}, at=AT)
    run.complete(at=AT)
    with pytest.raises(DomainError):
        run.complete(at=AT)


def test_fail_only_accepts_failure_reasons():
    run = start()
    for bad in (StopReason.COMPLETED, StopReason.GATE_PENDING):
        with pytest.raises(DomainError):
            run.fail(bad, "", at=AT)
    run.fail(StopReason.MAX_STEPS, "habis", at=AT)
    assert run.stop_reason is StopReason.MAX_STEPS and run.stop_detail == "habis"


def test_limits():
    run = start(max_steps=1, token_limit=1000)
    assert run.limit_reached() is None
    run.add_step(Turn("x", input_tokens=1), at=AT)
    assert run.limit_reached() is StopReason.MAX_STEPS
    run = start(max_steps=9, token_limit=10)
    run.add_step(Turn("x", input_tokens=6, output_tokens=4), at=AT)
    assert run.limit_reached() is StopReason.TOKEN_BUDGET


def test_gate_pauses_the_run_until_decided():
    run = start(gates=(("situs-publik", "situs publik"),))
    assert run.next_required_gate() == ("situs-publik", "situs publik")
    run.request_gate(gate_id="g1", kind="situs-publik", reason="situs publik", at=AT)
    assert run.stop_reason is StopReason.GATE_PENDING and not run.is_stopped
    with pytest.raises(DomainError, match="menunggu Gate"):
        run.add_step(Turn("x"), at=AT)
    with pytest.raises(DomainError, match="sudah ada Gate"):
        run.request_gate(gate_id="g2", kind="x", reason="y", at=AT)
    with pytest.raises(DomainError, match="selama Gate"):
        run.produce_handoff({"status": "selesai"}, at=AT) or run.complete(at=AT)


def test_gate_decision_needs_matching_id_and_a_human():
    run = start()
    with pytest.raises(DomainError, match="tidak ada Gate"):
        run.approve_gate("g1", by="rina", at=AT)
    run.request_gate(gate_id="g1", kind="k", reason="r", at=AT)
    with pytest.raises(DomainError, match="bukan Gate"):
        run.approve_gate("lain", by="rina", at=AT)
    with pytest.raises(DomainError, match="siapa manusianya"):
        run.approve_gate("g1", by="  ", at=AT)
    run.approve_gate("g1", by="rina", at=AT)
    assert run.pending_gate is None and run.gate_decisions == {"k": True}
    with pytest.raises(DomainError):
        run.reject_gate("g1", by="rina", at=AT)


def test_rejected_required_gate_is_visible():
    run = start(gates=(("arah-konsep", "pilih arah"),))
    run.request_gate(gate_id="g1", kind="arah-konsep", reason="pilih arah", at=AT)
    run.reject_gate("g1", by="lead", note="belum", at=AT)
    assert run.rejected_required_gate() == "arah-konsep"
    assert run.decision_notes == {"arah-konsep": "belum"} and run.gate_count == 1
    assert run.next_required_gate() is None


def test_tool_gate_keeps_the_turn_and_records_the_decision():
    run = start()
    call = ToolCall("c1", "write_file", {"path": "tokens/color.json"})
    turn = Turn("tulis token", (call,), (), 7, 3)
    run.request_gate(gate_id="g1", kind="token-komponen-bersama", reason="r", at=AT, turn=turn, call_id="c1")
    assert run.turn == turn
    run.approve_gate("g1", by="lead", at=AT)
    assert run.call_decisions == {"c1": True} and run.turn == turn
    run.add_step(turn.with_result(ToolResult("c1", "ok")), at=AT)
    assert run.turn is None and run.total_tokens == 10


def test_tool_gate_must_point_at_a_waiting_call():
    run = start()
    turn = turn_with_call("c1")  # already has its result
    with pytest.raises(DomainError, match="tidak sedang menunggu"):
        run.request_gate(gate_id="g", kind="k", reason="r", at=AT, turn=turn, call_id="c1")
    with pytest.raises(DomainError, match="giliran model"):
        run.request_gate(gate_id="g", kind="k", reason="r", at=AT, call_id="c1")


def test_denials_are_counted_from_recorded_results():
    run = start()
    call = ToolCall("c1", "write_file", {})
    run.add_step(Turn("x", (call,), (ToolResult("c1", "ditolak", is_error=True, denied=True),)), at=AT)
    assert run.denials == 1
    other = ToolCall("c2", "write_file", {})
    run.add_step(
        Turn("y", (other,), (ToolResult("c2", "ditolak manusia", is_error=True, denied=True, by_human=True),)), at=AT
    )
    assert run.denials == 1  # a person saying no at a gate is not a policy violation
    assert ToolResult.from_dict(run.steps[1].tool_results[0].to_dict()).by_human


def test_compaction_must_move_forward():
    run = start(max_steps=9)
    run.add_step(turn_with_call("a"), at=AT)
    run.add_step(turn_with_call("b"), at=AT)
    run.record_compaction(upto_step=0, dropped=1, at=AT)
    assert run.compacted_upto == 0
    with pytest.raises(DomainError):
        run.record_compaction(upto_step=0, dropped=1, at=AT)
    with pytest.raises(DomainError):
        run.record_compaction(upto_step=5, dropped=1, at=AT)


def test_replay_rebuilds_the_same_state():
    run = start(gates=(("situs-publik", "r"),))
    run.request_gate(gate_id="g1", kind="situs-publik", reason="r", at=AT)
    run.approve_gate("g1", by="rina", at=AT)
    run.add_step(turn_with_call(), at=AT)
    run.produce_handoff({"status": "selesai", "summary": "ok"}, at=AT)
    run.complete(at=AT)
    events = run.pull_events()
    assert [type(e) for e in events][1:3] == [GateRequested, type(events[2])]
    assert isinstance(events[3], StepCompleted) and isinstance(events[-1], RunCompleted)
    again = Run.replay(events)
    assert again.stop_reason is StopReason.COMPLETED
    assert again.steps == run.steps and again.handoff == run.handoff
    assert again.total_tokens == run.total_tokens and again.gate_decisions == {"situs-publik": True}
    assert again.pull_events() == []


def test_replay_requires_run_started_first():
    with pytest.raises(DomainError, match="diawali RunStarted"):
        Run.replay([])
    events = start().pull_events()
    with pytest.raises(DomainError, match="hanya boleh sekali"):
        Run.replay(events + events)


def test_start_validates_limits():
    with pytest.raises(DomainError):
        start(max_steps=0)
    with pytest.raises(DomainError):
        start(token_limit=0)


def test_value_objects_are_immutable_and_validated():
    budget = TokenBudget(10)
    assert budget.spend(4).remaining == 6 and budget.used == 0
    with pytest.raises(DomainError):
        budget.spend(-1)
    with pytest.raises(AttributeError):
        budget.used = 3  # type: ignore[misc]
    with pytest.raises(AttributeError):
        ToolCall("c", "x", {}).name = "y"  # type: ignore[misc]
    for bad in ("ux12", "UX-", "-1", "UX 1"):
        with pytest.raises(DomainError):
            TicketId(bad)
    with pytest.raises(DomainError):
        RunId("../x")
    assert ToolResult.from_dict(ToolResult("c", "x", denied=True).to_dict()).denied
