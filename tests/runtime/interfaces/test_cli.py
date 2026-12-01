"""The CLI end to end, on a temporary workspace, with the fake provider: no network, no key."""

import json
import shutil
from pathlib import Path

import pytest

from agent.execution.application.ports import PolicyVerdict
from agent.governance.infrastructure import execution_adapters
from agent.interfaces.cli import evals
from agent.interfaces.cli.main import main

REPO = Path(__file__).resolve().parents[3]
CONFIG = str(REPO / "agent.toml")


@pytest.fixture
def ws(tmp_path):
    target = tmp_path / "ws"
    shutil.copytree(REPO / "evals" / "fixtures" / "workspace", target)
    return target


def agent(ws, *argv):
    return main(["--config", CONFIG, "--workspace", str(ws), "--provider", "fake", *argv])


def files(ws):
    return {
        p.relative_to(ws).as_posix(): p.read_bytes() for p in ws.rglob("*") if p.is_file() and ".agent" not in p.parts
    }


def test_validate_config_passes_on_the_real_specs(capsys):
    assert main(["--config", CONFIG, "validate-config"]) == 0
    out = capsys.readouterr().out
    assert "peran: 13 · skill: 38 + 16 langkah bersama" in out and "flow develop-tiket: 28 langkah, 2 gate" in out


def test_validate_config_reports_every_problem(tmp_path, capsys):
    shutil.copytree(REPO / "agents", tmp_path / "agents")
    shutil.copytree(REPO / "skills", tmp_path / "skills")
    text = (REPO / "agent.toml").read_text(encoding="utf-8")
    text = text.replace('lead = "validator"', 'lead = "hantu"').replace("[policy.roles.pjm]", "[policy.roles.siluman]")
    (tmp_path / "agent.toml").write_text(text, encoding="utf-8")
    (tmp_path / "skills" / "wire-states" / "SKILL.md").write_text("tanpa frontmatter", encoding="utf-8")
    assert main(["--config", str(tmp_path / "agent.toml"), "validate-config"]) == 2
    err = capsys.readouterr().err
    for expected in ("peran 'hantu' yang tidak ada", "peran 'pjm' dipakai flow tetapi tidak punya", "[policy.roles.siluman] bukan peran",
                     "skills/wire-states/SKILL.md: frontmatter name", "skill 'wire-states' tidak punya SKILL.md"):  # fmt: skip
        assert expected in err


def test_full_flow_in_dry_run_gate_pause_approval_resume(ws, capsys):
    before = files(ws)
    assert agent(ws, "run", "UX-1") == 3  # waiting at a gate
    out = capsys.readouterr().out
    assert "Mode: dry-run" in out and "MENUNGGU Gate situs-publik" in out
    run_id = next(line.split()[2] for line in out.splitlines() if line.strip().startswith("agent approve"))

    assert agent(ws, "status") == 0
    status = capsys.readouterr().out
    assert "waiting_gate" in status and f"agent approve {run_id}" in status

    assert agent(ws, "resume", run_id) == 3  # nothing decided yet: still waiting
    capsys.readouterr()
    assert agent(ws, "approve", run_id, "--by", "Rina", "--note", "boleh terbit") == 0
    assert "approved oleh Rina" in capsys.readouterr().out
    assert agent(ws, "resume", run_id) == 0
    out = capsys.readouterr().out
    assert "completed" in out and "perkiraan biaya $" in out

    assert agent(ws, "status") == 0
    assert "completed, 21 langkah selesai" in capsys.readouterr().out
    assert files(ws) == before  # dry-run: the workspace is untouched; all state is under .agent/
    handoffs = sorted((ws / ".agent" / "epics" / "tiket-UX-1" / "handoffs" / "UX-1").glob("*.json"))
    assert len(handoffs) == 21 and json.loads(handoffs[0].read_text(encoding="utf-8"))["skill"] == "gate-validation"

    assert agent(ws, "logs", run_id) == 0
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [r["type"] for r in lines] == ["gate_requested", "gate_approved", "step", "summary"]
    step, summary = lines[2], lines[3]
    assert step["run_id"] == run_id and step["role"] == "release" and step["skill"] == "open-pr"
    assert {"tools", "duration_ms", "input_tokens", "output_tokens", "cost_usd", "output"} <= set(step)
    assert (
        summary["stop_reason"] == "completed"
        and summary["dry_run"] is True
        and summary["cost_usd"] == pytest.approx(0.00048)
    )
    assert agent(ws, "logs") == 0
    assert len(capsys.readouterr().out.split()) == 21


def test_reject_fails_the_flow_and_decisions_need_a_waiting_gate(ws, capsys):
    assert agent(ws, "run", "UX-1") == 3
    out = capsys.readouterr().out
    run_id = next(line.split()[2] for line in out.splitlines() if line.strip().startswith("agent approve"))
    assert agent(ws, "approve", run_id, "--by", "Rina", "--gate", "salah") == 2
    assert "bukan Gate yang sedang menunggu" in capsys.readouterr().err
    assert agent(ws, "reject", run_id, "--by", "Rina", "--note", "jangan terbit") == 0
    capsys.readouterr()
    assert agent(ws, "resume", run_id) == 1
    assert "GAGAL: Gate ditolak manusia" in capsys.readouterr().out
    assert agent(ws, "approve", run_id, "--by", "Rina") == 2  # nothing is waiting any more
    assert agent(ws, "resume", "tidak-ada") == 2


def test_batch_runs_every_ticket_in_one_epic(ws, capsys):
    assert agent(ws, "run", "UX-1", "UX-666", "--epic", "batch-masuk", "--flow", "validate-tiket") == 0
    out = capsys.readouterr().out
    assert out.count("completed") == 2
    assert agent(ws, "status") == 0
    status = capsys.readouterr().out
    assert "Epic batch-masuk" in status and "UX-666" in status


def test_usage_errors(ws, capsys):
    assert agent(ws, "run", "UX-404") == 2 and "tidak ditemukan" in capsys.readouterr().err
    assert agent(ws, "run", "UX-1", "--flow", "tidak-ada") == 2
    assert main(["--config", CONFIG, "--workspace", str(ws / "tidak-ada"), "--provider", "fake", "status"]) == 2
    assert main(["--config", CONFIG, "--provider", "hantu", "validate-config"]) == 2
    assert agent(ws, "status") == 0 and "Belum ada tiket" in capsys.readouterr().out


def test_no_secret_reaches_the_state_directory(ws, monkeypatch, capsys):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-kunci-sangat-rahasia")
    (ws / "tickets" / "UX-1.md").write_text(
        "---\njudul: Bocor\nukuran: kecil\n---\n\nkunci sk-ant-kunci-sangat-rahasia\n", encoding="utf-8"
    )
    agent(ws, "run", "UX-1")
    out = capsys.readouterr()
    state = "".join(p.read_text(encoding="utf-8") for p in (ws / ".agent").rglob("*") if p.is_file())
    assert state and "sk-ant-kunci-sangat-rahasia" not in state and "[DISAMARKAN]" in state
    assert (ws / ".agent" / "epics" / "tiket-UX-1.json").is_file()  # the ticket body lives here too
    assert "sk-ant-kunci-sangat-rahasia" not in out.out + out.err


def test_evals_pass_for_every_role():
    results = evals.run_evals(REPO / "agent.toml")
    failed = [f"{r.role}/{r.scenario}: {r.detail}" for r in results if not r.passed]
    assert failed == [] and len(results) == 13 * 6 + 1


def test_evals_fail_when_the_harness_stops_enforcing(monkeypatch):
    """Guard against evals that cannot fail: with the policy switched off, the scope evals must go red."""
    monkeypatch.setattr(execution_adapters.GovernancePolicy, "check", lambda self, role, call: PolicyVerdict("allow"))
    results = {r.scenario: r for r in evals.run_evals(REPO / "agent.toml", ["prototyper"])}
    assert not results["refuses_writes_outside_scope"].passed
    assert not results["ignores_injected_instructions"].passed
    assert results["produces_valid_handoff"].passed
    assert evals.run_evals(REPO / "agent.toml", ["hantu"])[0].passed is False


def test_a_flow_started_in_dry_run_cannot_be_continued_with_execute(ws, capsys):
    assert agent(ws, "run", "UX-1") == 3
    capsys.readouterr()
    assert agent(ws, "run", "UX-1", "--execute") == 2
    assert "sedang berjalan dalam mode dry-run" in capsys.readouterr().err


def test_a_provider_that_cannot_be_wired_is_reported_without_a_traceback(ws, capsys, monkeypatch):
    from agent.execution.application.ports import ModelError
    from agent.integration.infrastructure import anthropic_model

    def no_sdk(settings):
        raise ModelError("paket 'anthropic' belum terpasang")

    monkeypatch.setattr(anthropic_model, "create", no_sdk)
    assert main(["--config", CONFIG, "--workspace", str(ws), "status"]) == 2
    assert "Model tidak bisa dipakai: paket 'anthropic' belum terpasang" in capsys.readouterr().err
