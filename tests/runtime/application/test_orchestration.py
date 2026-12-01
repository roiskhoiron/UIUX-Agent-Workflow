"""Orchestration: epic -> tickets -> role dispatch, with in-memory adapters and a scripted fake model."""

import pytest

from agent.execution.application.agent_loop import LoopDeps
from agent.execution.application.ports import ModelError, PolicyVerdict
from agent.execution.application.service import ExecutionService
from agent.execution.infrastructure.memory import FakeClock, InMemoryRunRepository, InMemoryTools, StaticPolicy
from agent.governance.application.gates import ApproveGate, RejectGate
from agent.governance.infrastructure.execution_adapters import ExecutionGateLedger
from agent.integration.infrastructure.scripted_model import ScriptedModel, call, handoff, say
from agent.shared.kernel import DomainError
from agent.workflow.application.ports import Catalog, LoadResult, OrchestrationSettings, TicketSnapshot
from agent.workflow.application.run_ticket import RunTicket
from agent.workflow.application.use_cases import ResumeRun, RunEpic, ValidateConfig
from agent.workflow.domain.model import FlowStep, GateSpec, Role, Skill, SkillFlow, TicketSize
from agent.workflow.infrastructure.execution_dispatcher import ExecutionDispatcher, SequentialRunIds, handoff_contract
from agent.workflow.infrastructure.memory import InMemoryDocsPlatform, InMemoryEpicRepository, InMemoryTicketPlatform

BIG = frozenset({TicketSize.BESAR})
TOOLS = ("read_file", "write_file")
ROLES = {r: Role(r, r.title(), f"peran {r}", f"Instruksi peran {r}.") for r in ("validator", "prototyper", "release")}
SKILLS = {
    "size-design": Skill("size-design", "ukuran", "Tentukan ukuran tiket."),
    "explore-concepts": Skill("explore-concepts", "konsep", "Tiga arah."),
    "build-screens": Skill("build-screens", "layar", "Susun layar."),
    "open-pr": Skill("open-pr", "pr", "Buka PR.", shared=True),
}
FLOW = SkillFlow(
    "develop-tiket", "kerjakan tiket", "SOP develop",
    (
        FlowStep("size-design", "validator"),
        FlowStep("explore-concepts", "prototyper", BIG),
        FlowStep("build-screens", "prototyper"),
        FlowStep("open-pr", "release", gates=(GateSpec("situs-publik", "desain belum dirilis"),)),
    ),
)  # fmt: skip
CATALOG = Catalog(ROLES, SKILLS, {"develop-tiket": FLOW})
TICKETS = {
    "UX-1": TicketSnapshot("UX-1", "Layar masuk", "Sebagai pengguna aku ingin masuk."),
    "UX-2": TicketSnapshot("UX-2", "Layar daftar", "Daftar pesanan.", size="kecil"),
}


class World:
    def __init__(self, script=(), *, fallback=None, policy=None, retry_limit=1):
        self.runs, self.epics, self.docs = InMemoryRunRepository(), InMemoryEpicRepository(), InMemoryDocsPlatform()
        self.platform = InMemoryTicketPlatform(TICKETS)
        self.tools = InMemoryTools({"write_file": lambda c, _: "tertulis", "read_file": lambda c, _: "isi"})
        self.model = ScriptedModel(script, fallback=fallback)
        clock = FakeClock()
        deps = LoopDeps(self.model, self.tools, policy or StaticPolicy(), self.runs, clock, handoff_contract)
        self.execution = ExecutionService(deps)
        dispatcher = ExecutionDispatcher(
            self.execution, lambda role: ("read_file", "write_file"), max_steps=5, token_budget=10_000
        )
        settings = OrchestrationSettings(default_size="sedang", retry_limit=retry_limit)
        self.run_ticket = RunTicket(
            CATALOG, self.epics, self.platform, self.docs, dispatcher, SequentialRunIds(clock), settings
        )
        self.resume = ResumeRun(self.run_ticket, self.epics, dispatcher)
        ledger = ExecutionGateLedger(self.execution)
        self.approve, self.reject = ApproveGate(ledger, clock), RejectGate(ledger, clock)


def test_full_flow_pauses_at_the_gate_then_completes_after_approval_and_resume():
    w = World(fallback=lambda _: handoff())
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    assert report.waiting and report.gate_kind == "situs-publik" and report.position == 2
    assert [s.skill for s in report.steps] == ["size-design", "build-screens", "open-pr"]  # sedang: no concepts
    epic = w.epics.get("tiket-UX-1")
    assert epic.pending_gates == {report.gate_id}
    gate = w.approve.execute(report.gate_run, by="rina", note="boleh terbit")
    assert gate.id == report.gate_id
    report = w.resume.execute(report.gate_run)
    assert report.state == "completed" and report.position == report.total_steps == 3
    ticket = w.epics.get("tiket-UX-1").tickets[0]
    assert [h.skill for h in ticket.handoffs] == ["size-design", "build-screens", "open-pr"]
    assert ticket.handoffs[2].inputs == ("size-design", "build-screens") and not ticket.pending_gates
    assert w.docs.documents == {}  # dry-run publishes nothing


def test_ticket_size_from_a_handoff_changes_which_steps_run():
    w = World([handoff(outputs={"ukuran": "besar"})], fallback=lambda _: handoff())
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    assert [s.skill for s in report.steps] == ["size-design", "explore-concepts", "build-screens", "open-pr"]


def test_each_role_gets_only_its_own_instructions_the_ticket_as_data_and_prior_handoffs():
    w = World([handoff(summary="ukuran sedang")], fallback=lambda _: handoff())
    w.run_ticket.execute("UX-1", "develop-tiket")
    first, second = w.model.requests[0], w.model.requests[1]
    assert "Instruksi peran validator" in first.system and "Tentukan ukuran tiket" in first.system
    assert "Instruksi peran prototyper" in second.system and "validator" not in second.system
    assert "Susun layar" in second.system and "Tentukan ukuran tiket" not in second.system
    prompt = second.messages[0].text
    assert '<data sumber="tiket" tepercaya="tidak">' in prompt and "Sebagai pengguna aku ingin masuk." in prompt
    assert "`size-design` (validator): ukuran sedang" in prompt
    assert "SOP develop" not in second.system  # only shared steps get the flow SOP


def test_shared_step_gets_the_flow_sop_and_non_dry_run_publishes_handoffs():
    w = World(fallback=lambda _: handoff())
    report = w.run_ticket.execute("UX-2", "develop-tiket", dry_run=False)
    w.approve.execute(report.gate_run, by="rina")
    report = w.resume.execute(report.gate_run)
    assert report.state == "completed"
    assert "SOP develop" in w.model.requests[-1].system and "Mode dry-run" not in w.model.requests[-1].system
    assert sorted(w.docs.documents) == [
        "UX-2/handoff/01-size-design.json", "UX-2/handoff/02-build-screens.json", "UX-2/handoff/03-open-pr.json",
    ]  # fmt: skip


def test_rejected_gate_fails_the_flow():
    w = World(fallback=lambda _: handoff())
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    w.reject.execute(report.gate_run, by="rina", note="jangan terbit dulu")
    report = w.resume.execute(report.gate_run)
    assert report.state == "failed" and "Gate ditolak manusia" in report.failure
    assert len(w.model.requests) == 2  # open-pr never reached the model


def test_failure_is_retried_then_escalated_to_a_gate():
    failing = [ModelError("putus"), ModelError("putus")]
    w = World(failing, fallback=lambda _: handoff(), retry_limit=1)
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    assert [s.outcome for s in report.steps] == ["gagal", "gagal", "gate"]
    assert report.waiting and report.gate_kind == "eskalasi" and "gagal 2 kali" in report.gate_reason
    w.approve.execute(report.gate_run, by="rina", note="coba lagi, server sudah pulih")
    report = w.resume.execute(report.gate_run)
    assert report.gate_kind == "situs-publik"  # escalation approved, flow went on to the next gate
    assert "Percobaan sebelumnya gagal" in w.model.requests[2].messages[0].text
    assert "Gerbang eskalasi: coba lagi, server sudah pulih" in w.model.requests[2].messages[0].text


def test_a_question_becomes_a_gate_and_the_answer_reaches_the_role():
    ask = handoff("butuh_jawaban", "butuh keputusan", questions=["Token peringatan baru boleh?"])
    w = World([ask], fallback=lambda _: handoff())
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    assert report.gate_kind == "pertanyaan" and "Token peringatan baru boleh?" in report.gate_reason
    assert [s.outcome for s in report.steps] == ["butuh_jawaban", "gate"]
    w.approve.execute(report.gate_run, by="lead", note="Boleh, pakai color.feedback.warning")
    w.resume.execute(report.gate_run)
    prompt = w.model.requests[1].messages[0].text
    assert (
        "Token peringatan baru boleh?" in prompt and "Gerbang pertanyaan: Boleh, pakai color.feedback.warning" in prompt
    )


def test_invalid_handoff_counts_as_a_failed_attempt():
    w = World([say("selesai"), say("selesai")], fallback=lambda _: handoff())
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    assert report.steps[0].outcome == "gagal" and report.steps[1].outcome == "selesai"


def test_resume_continues_an_interrupted_run_of_the_current_step():
    w = World([handoff(), call("read_file", path="a"), RuntimeError("proses mati")], fallback=lambda _: handoff())
    with pytest.raises(RuntimeError):
        w.run_ticket.execute("UX-1", "develop-tiket")
    ticket = w.epics.get("tiket-UX-1").tickets[0]
    assert ticket.position == 1 and ticket.current_run is not None
    report = w.resume.execute(ticket.current_run)
    assert report.gate_kind == "situs-publik"
    assert [h.skill for h in w.epics.get("tiket-UX-1").tickets[0].handoffs] == ["size-design", "build-screens"]
    assert len(w.runs.list_ids()) == 3  # the interrupted run was continued, not started again


def test_resume_refuses_a_run_that_no_ticket_is_waiting_on():
    w = World(fallback=lambda _: handoff())
    with pytest.raises(DomainError, match="bukan run yang sedang berjalan"):
        w.resume.execute("tidak-ada")
    with pytest.raises(DomainError, match="tidak sedang menunggu Gate"):
        w.approve.execute(w.run_ticket.execute("UX-1", "develop-tiket").steps[0].run_id, by="rina")


def test_gate_decision_needs_the_right_gate_and_a_named_human():
    w = World(fallback=lambda _: handoff())
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    with pytest.raises(DomainError, match="bukan Gate yang sedang menunggu"):
        w.approve.execute(report.gate_run, by="rina", gate_id="salah")
    with pytest.raises(DomainError, match="siapa manusianya"):
        w.approve.execute(report.gate_run, by=" ")


def test_run_epic_runs_every_ticket_and_one_waiting_ticket_does_not_block_the_next():
    w = World(fallback=lambda _: handoff())
    report = RunEpic(w.run_ticket).execute("batch-1", ["UX-1", "UX-2"], "develop-tiket")
    assert [t.ticket_id for t in report.tickets] == ["UX-1", "UX-2"] and not report.complete
    assert all(t.waiting for t in report.tickets)
    assert len(w.epics.get("batch-1").tickets) == 2 and len(w.epics.get("batch-1").pending_gates) == 2
    for t in report.tickets:
        w.approve.execute(t.gate_run, by="rina")
        assert w.resume.execute(t.gate_run).state == "completed"
    assert w.epics.get("batch-1").is_complete
    with pytest.raises(DomainError):
        RunEpic(w.run_ticket).execute("batch-2", [], "develop-tiket")
    with pytest.raises(DomainError, match="lebih dari sekali: UX-1"):
        RunEpic(w.run_ticket).execute("batch-2", ["UX-1", "UX-2", "UX-1"], "develop-tiket")
    assert w.epics.get("batch-2") is None  # refused before anything ran


def test_tool_gate_inside_a_step_pauses_the_ticket():
    def rule(role, c):
        if str(c.arguments.get("path", "")).startswith("tokens/"):
            return PolicyVerdict("needs_approval", "token bersama", "token-komponen-bersama")
        return PolicyVerdict("allow")

    script = [handoff(), call("write_file", path="tokens/color.json", content="{}")]
    w = World(script, fallback=lambda _: handoff(), policy=StaticPolicy(rule))
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    assert report.gate_kind == "token-komponen-bersama" and w.tools.executed == []
    w.approve.execute(report.gate_run, by="lead")
    report = w.resume.execute(report.gate_run)
    assert [c.arguments["path"] for c in w.tools.executed] == ["tokens/color.json"]
    assert report.gate_kind == "situs-publik"


def test_unknown_flow_and_validate_config():
    w = World()
    with pytest.raises(DomainError, match="skill flow tidak dikenal"):
        w.run_ticket.execute("UX-1", "tidak-ada")

    class Source:
        def __init__(self, catalog, problems=()):
            self.result = LoadResult(catalog, tuple(problems))

        def load(self):
            return self.result

    _, problems = ValidateConfig(Source(CATALOG), [lambda c: []]).execute()
    assert problems == []
    broken = Catalog({}, {"size-design": SKILLS["size-design"]}, {"develop-tiket": FLOW})
    _, problems = ValidateConfig(Source(broken, ["frontmatter rusak"]), [lambda c: ["cek tambahan"]]).execute()
    assert "frontmatter rusak" in problems and "cek tambahan" in problems
    assert any("peran 'validator' yang tidak ada" in p for p in problems)
    assert any("skill 'open-pr' tidak ada" in p for p in problems)
    assert any("tidak ada skill flow" in p for p in ValidateConfig(Source(Catalog({}, {}, {}))).execute()[1])


def test_run_ids_are_never_reused_across_processes():
    taken = {"UX-1-open-pr-20260101000001-1", "UX-1-open-pr-20260101000002-1"}

    class Frozen:
        def now(self):
            return "2026-01-01T00:00:01+00:00"

        def monotonic_ms(self):
            return 0

    ids = SequentialRunIds(Frozen(), lambda run_id: run_id in taken)
    assert ids.next("UX-1", "open-pr") == "UX-1-open-pr-20260101000001-2"
    assert ids.next("UX-1", "open-pr") == "UX-1-open-pr-20260101000001-3"


def test_a_second_gate_in_the_same_run_replaces_the_first_on_the_ticket():
    def rule(role, c):
        return (
            PolicyVerdict("needs_approval", "r", "token-komponen-bersama")
            if c.name == "write_file"
            else PolicyVerdict("allow")
        )

    script = [
        handoff(),
        call("write_file", id="a", path="tokens/a", content="x"),
        call("write_file", id="b", path="tokens/b", content="x"),
    ]
    w = World(script, fallback=lambda _: handoff(), policy=StaticPolicy(rule))
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    first = report.gate_id
    w.approve.execute(report.gate_run, by="lead")
    report = w.resume.execute(report.gate_run)
    assert report.gate_id != first and w.epics.get("tiket-UX-1").pending_gates == {report.gate_id}


def test_an_unknown_ticket_size_from_a_role_is_a_failed_attempt_not_a_crash():
    w = World(
        [handoff(outputs={"ukuran": "raksasa"}), handoff(outputs={"ukuran": "kecil"})], fallback=lambda _: handoff()
    )
    report = w.run_ticket.execute("UX-1", "develop-tiket")
    assert [s.outcome for s in report.steps[:2]] == ["gagal", "selesai"] and report.gate_kind == "situs-publik"
    ticket = w.epics.get("tiket-UX-1").tickets[0]
    assert ticket.size.value == "kecil" and [h.skill for h in ticket.handoffs][:1] == ["size-design"]


def test_continuing_a_dry_run_flow_with_real_writes_is_refused():
    w = World(fallback=lambda _: handoff())
    report = w.run_ticket.execute("UX-1", "develop-tiket", dry_run=True)
    with pytest.raises(DomainError, match="sedang berjalan dalam mode dry-run"):
        w.run_ticket.execute("UX-1", "develop-tiket", dry_run=False)
    w.approve.execute(report.gate_run, by="rina")
    assert w.resume.execute(report.gate_run).state == "completed"
    assert w.run_ticket.execute("UX-2", "develop-tiket", dry_run=False).waiting  # another ticket is free to differ
