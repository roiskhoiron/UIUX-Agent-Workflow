"""File-based run and epic repositories."""

import json

import pytest

from agent.execution.domain.model import Run, ToolCall, ToolResult, Turn
from agent.execution.infrastructure.file_run_repository import FileRunRepository
from agent.integration.domain.redaction import Redactor
from agent.shared.kernel import DomainError, RunId, TicketId
from agent.workflow.domain.model import Epic, Handoff, HandoffStatus, Ticket, TicketSize
from agent.workflow.infrastructure.file_epic_repository import FileEpicRepository

AT = "2026-01-01T00:00:00+00:00"


def sample_run():
    run = Run.start(
        run_id=RunId("UX-1-wire-states-1"), ticket_id=TicketId("UX-1"), flow="develop-tiket", skill="wire-states",
        role="prototyper", system="sistem", prompt="kerjakan", tools=("read_file",), max_steps=5, token_limit=1000,
        dry_run=True, gates=(("situs-publik", "alasan"),), at=AT,
    )  # fmt: skip
    run.request_gate(gate_id="g1", kind="situs-publik", reason="alasan", at=AT)
    run.approve_gate("g1", by="rina", note="kunci sk-rahasia-sekali", at=AT)
    call = ToolCall("c1", "read_file", {"path": "a.txt"})
    turn = Turn(
        "baca", (call,), (ToolResult("c1", "isi"),), 10, 5, ({"type": "thinking", "thinking": "", "signature": "s"},)
    )
    run.add_step(turn, duration_ms=12, at=AT)
    return run


def test_events_round_trip_through_the_append_only_log(tmp_path):
    repo = FileRunRepository(tmp_path / "runs")
    run = sample_run()
    first = run.pull_events()
    repo.append(run.id, first[:2])
    repo.append(run.id, first[2:])
    repo.append(run.id, [])
    assert repo.exists(run.id) and repo.list_ids() == ["UX-1-wire-states-1"]
    loaded = repo.load(run.id)
    assert loaded == first  # tuples, nested gates, and provider blocks all come back equal
    again = Run.replay(loaded)
    assert again.steps == run.steps and again.gate_decisions == {"situs-publik": True}
    assert again.steps[0].provider_content[0]["signature"] == "s"
    lines = repo.path(run.id).read_text(encoding="utf-8").splitlines()
    assert len(lines) == 4 and json.loads(lines[0])["type"] == "RunStarted"


def test_log_only_grows_and_a_cut_off_last_line_is_ignored(tmp_path):
    repo = FileRunRepository(tmp_path / "runs")
    run = sample_run()
    repo.append(run.id, run.pull_events())
    before = repo.path(run.id).read_text(encoding="utf-8")
    run.produce_handoff({"status": "selesai", "summary": "ok"}, at=AT)
    repo.append(run.id, run.pull_events())
    after = repo.path(run.id).read_text(encoding="utf-8")
    assert after.startswith(before) and len(repo.load(run.id)) == 5
    with repo.path(run.id).open("a", encoding="utf-8") as handle:
        handle.write('{"type": "RunCompleted", "run_id": "UX-1')  # crash in the middle of a write
    assert len(repo.load(run.id)) == 5
    repo.path(run.id).write_text("rusak\n" + after, encoding="utf-8")
    with pytest.raises(DomainError, match="rusak di baris 1"):
        repo.load(run.id)
    with pytest.raises(DomainError, match="tidak ada"):
        repo.load(RunId("lain"))


def test_secrets_never_reach_the_log(tmp_path):
    repo = FileRunRepository(tmp_path / "runs", redact=Redactor(("sk-rahasia-sekali",)).redact)
    run = sample_run()
    repo.append(run.id, run.pull_events())
    text = repo.path(run.id).read_text(encoding="utf-8")
    assert "sk-rahasia-sekali" not in text and "[DISAMARKAN]" in text


def test_epic_round_trip_and_handoff_files(tmp_path):
    repo = FileEpicRepository(tmp_path / "epics")
    assert repo.get("batch-1") is None and repo.list_ids() == []
    ticket = Ticket(TicketId("UX-1"), "Layar masuk", "isi")
    ticket.start_flow("develop-tiket")
    ticket.record_handoff(
        Handoff("size-design", "validator", HandoffStatus.SELESAI, "sedang", outputs={"ukuran": "sedang"})
    )
    ticket.begin_run("run-2")
    ticket.open_gate("run-2-g1")
    ticket.open_questions = ["boleh?"]
    epic = Epic("batch-1", "Batch", [ticket, Ticket(TicketId("UX-2"), "Lain")])
    repo.save(epic)
    repo.save(epic)
    loaded = repo.get("batch-1")
    assert loaded == epic and loaded.tickets[0].size is TicketSize.SEDANG
    assert repo.find_by_run("run-2").id == "batch-1" and repo.find_by_run("tidak-ada") is None
    files = sorted(p.name for p in repo.handoff_dir("batch-1", "UX-1").iterdir())
    assert files == ["01-size-design.json"]
    handoff = json.loads((repo.handoff_dir("batch-1", "UX-1") / files[0]).read_text(encoding="utf-8"))
    assert Handoff.from_dict(handoff).outputs == {"ukuran": "sedang"}
    assert repo.list_ids() == ["batch-1"]


def test_epic_id_cannot_escape_the_state_folder(tmp_path):
    repo = FileEpicRepository(tmp_path / "epics")
    repo.save(Epic("../../luar", "x"))
    assert [p.name for p in (tmp_path / "epics").iterdir()] == ["_.._luar.json"]
    assert not (tmp_path.parent / "luar.json").exists()
