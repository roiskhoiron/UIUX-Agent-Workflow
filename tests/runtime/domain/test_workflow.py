"""Workflow domain invariants: Epic, Ticket, SkillFlow, Handoff."""

import pytest

from agent.shared.kernel import DomainError, TicketId
from agent.workflow.domain.model import (
    Epic,
    FlowState,
    FlowStep,
    GateSpec,
    Handoff,
    HandoffStatus,
    SkillFlow,
    Ticket,
    TicketSize,
    TicketStatus,
)


def ticket(kode="UX-1"):
    return Ticket(TicketId(kode), "Layar masuk")


def done_handoff(skill="size-design", **outputs):
    return Handoff(skill, "validator", HandoffStatus.SELESAI, "ok", outputs=outputs)


def test_ticket_cannot_be_done_while_a_gate_is_pending():
    t = ticket()
    t.start_flow("develop-tiket")
    t.open_gate("g1")
    assert t.flow_state is FlowState.WAITING_GATE
    with pytest.raises(DomainError, match="selama ada Gate"):
        t.mark_done()
    t.close_gate("g1")
    assert t.flow_state is FlowState.RUNNING
    t.mark_done()
    assert t.status is TicketStatus.DONE


def test_agents_never_move_a_ticket_to_done():
    t = ticket()
    t.move_to(TicketStatus.IN_PROGRESS)
    with pytest.raises(DomainError, match="Done hanya oleh manusia"):
        t.move_to(TicketStatus.DONE)
    assert t.status is TicketStatus.IN_PROGRESS


def test_ticket_cannot_advance_or_finish_while_a_gate_is_pending():
    t = ticket()
    t.start_flow("develop-tiket")
    t.open_gate("g1")
    with pytest.raises(DomainError):
        t.record_handoff(done_handoff())
    with pytest.raises(DomainError):
        t.complete_flow()


def test_only_a_finished_handoff_advances_the_ticket():
    t = ticket()
    t.start_flow("validate-tiket")
    with pytest.raises(DomainError, match="berstatus selesai"):
        t.record_handoff(Handoff("x", "spv", HandoffStatus.GAGAL, "gagal"))
    t.record_handoff(done_handoff(ukuran="Besar"))
    assert t.position == 1 and t.size is TicketSize.BESAR and t.attempts == 0


def test_failed_attempts_are_counted_and_reset():
    t = ticket()
    t.start_flow("develop-tiket")
    t.begin_run("run-1")
    assert t.record_failed_attempt() == 1 and t.current_run is None
    assert t.record_failed_attempt() == 2
    t.record_handoff(done_handoff())
    assert t.attempts == 0


def test_ticket_runs_one_flow_at_a_time():
    t = ticket()
    t.start_flow("validate-tiket")
    t.record_handoff(done_handoff())
    t.start_flow("validate-tiket")  # resuming keeps progress
    assert t.position == 1
    with pytest.raises(DomainError, match="masih menjalankan"):
        t.start_flow("develop-tiket")
    t.complete_flow()
    t.start_flow("develop-tiket")
    assert t.position == 0 and t.handoffs == []


def test_no_flow_no_progress():
    t = ticket()
    with pytest.raises(DomainError, match="tidak sedang menjalankan"):
        t.record_handoff(done_handoff())
    with pytest.raises(DomainError):
        t.close_gate("tidak-ada")
    with pytest.raises(DomainError, match="ukuran tiket"):
        t.set_size("raksasa")


def test_epic_owns_unique_tickets():
    epic = Epic("batch-1", "Batch masuk", [ticket("UX-1")])
    epic.add_ticket(ticket("UX-2"))
    with pytest.raises(DomainError, match="sudah ada"):
        epic.add_ticket(ticket("UX-1"))
    with pytest.raises(DomainError):
        Epic("batch", "x", [ticket("UX-1"), ticket("UX-1")])
    for bad in (" ", "../x", "a/b", ".x"):
        with pytest.raises(DomainError, match="id epic tidak sah"):
            Epic(bad, "x")
    with pytest.raises(DomainError, match="tidak ada di epic"):
        epic.ticket(TicketId("UX-9"))
    assert epic.has_ticket(TicketId("UX-2")) and not epic.is_complete


def test_epic_completion_and_pending_gates_follow_its_tickets():
    a, b = ticket("UX-1"), ticket("UX-2")
    epic = Epic("batch-1", "x", [a, b])
    for t in (a, b):
        t.start_flow("develop-tiket")
    a.open_gate("g1")
    assert epic.pending_gates == {"g1"}
    a.close_gate("g1")
    a.complete_flow()
    assert not epic.is_complete
    b.complete_flow()
    assert epic.is_complete and not Epic("kosong", "x").is_complete


def test_skill_flow_filters_steps_by_ticket_size():
    big = frozenset({TicketSize.BESAR})
    flow = SkillFlow(
        "develop-tiket",
        "d",
        "sop",
        (
            FlowStep("write-flow", "information-architect", frozenset({TicketSize.SEDANG, TicketSize.BESAR})),
            FlowStep("explore-concepts", "desainer-visual", big),
            FlowStep("build-screens", "prototyper", gates=(GateSpec("arah-konsep", "r", big),)),
        ),
    )
    assert [s.skill for s in flow.steps_for(TicketSize.KECIL)] == ["build-screens"]
    assert len(flow.steps_for(TicketSize.BESAR)) == 3
    gate = flow.steps[2].gates[0]
    assert gate.applies_to(TicketSize.BESAR) and not gate.applies_to(TicketSize.KECIL)
    with pytest.raises(DomainError, match="tidak punya langkah"):
        SkillFlow("x", "d", "sop", ())


def test_handoff_schema():
    h = Handoff.from_payload(
        {
            "status": "selesai",
            "summary": " ok ",
            "outputs": {"ukuran": "kecil"},
            "artifacts": ["a.md"],
            "next_role": "qa",
        },
        skill="size-design",
        role="validator",
        inputs=("read-ticket",),
    )
    assert h.status is HandoffStatus.SELESAI and h.summary == "ok" and h.inputs == ("read-ticket",)
    assert Handoff.from_dict(h.to_dict()) == h


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ([], "objek JSON"),
        ({"status": "beres", "summary": "x"}, "status handoff"),
        ({"status": "selesai"}, "summary"),
        ({"status": "selesai", "summary": "  "}, "summary"),
        ({"status": "selesai", "summary": "x", "outputs": {"a": 1}}, "outputs"),
        ({"status": "selesai", "summary": "x", "artifacts": "a.md"}, "artifacts"),
        ({"status": "selesai", "summary": "x", "next_role": 3}, "next_role"),
        ({"status": "selesai", "summary": "x", "perintah": "rm"}, "tidak dikenal"),
        ({"status": "butuh_jawaban", "summary": "x"}, "questions"),
    ],
)
def test_handoff_rejects_invalid_payloads(payload, message):
    with pytest.raises(DomainError, match=message):
        Handoff.from_payload(payload, skill="s", role="r")


def test_a_question_clears_the_run_and_is_answered_by_the_next_handoff():
    t = ticket()
    t.start_flow("develop-tiket")
    t.begin_run("run-1")
    with pytest.raises(DomainError, match="pertanyaan kosong"):
        t.ask(())
    t.ask(("Token peringatan baru boleh?",))
    assert t.open_questions == ["Token peringatan baru boleh?"] and t.current_run is None
    t.record_handoff(done_handoff())
    assert t.open_questions == []


def test_an_invalid_size_in_a_handoff_changes_nothing():
    t = ticket()
    t.start_flow("validate-tiket")
    with pytest.raises(DomainError, match="ukuran tiket"):
        t.record_handoff(done_handoff(ukuran="raksasa"))
    assert t.position == 0 and t.handoffs == [] and t.size is None  # all or nothing


def test_a_flow_never_mixes_dry_run_and_real_writes():
    t = ticket()
    t.start_flow("develop-tiket", dry_run=True)
    t.start_flow("develop-tiket", dry_run=True)
    with pytest.raises(DomainError, match="mode dry-run"):
        t.start_flow("develop-tiket", dry_run=False)
    t.complete_flow()
    t.start_flow("develop-tiket", dry_run=False)  # a finished flow may be run again for real
    assert t.dry_run is False and t.position == 0


def test_a_run_waits_at_one_gate_at_a_time():
    t = ticket()
    t.start_flow("develop-tiket")
    t.wait_at("run-1-g1")
    t.wait_at("run-1-g2")  # the first was decided, the same run now waits at a second gate
    assert t.pending_gates == {"run-1-g2"} and t.flow_state is FlowState.WAITING_GATE
    t.gates_decided()
    assert t.pending_gates == set() and t.flow_state is FlowState.RUNNING
    t.fail_flow("x")
    t.start_flow("develop-tiket")
    assert t.pending_gates == set() and t.open_questions == []
