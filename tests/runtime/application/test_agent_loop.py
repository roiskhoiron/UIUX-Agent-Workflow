"""The agent loop with in-memory adapters and a scripted fake model."""

import json

import pytest

from agent.execution.application.agent_loop import LoopDeps
from agent.execution.application.ports import LoopSettings, ModelError, OutputCheck, PolicyVerdict
from agent.execution.application.service import ExecutionService, StartRun
from agent.execution.domain.events import ContextCompacted, GateRequested, RunFailed, StepCompleted
from agent.execution.infrastructure.memory import FakeClock, InMemoryRunRepository, InMemoryTools, StaticPolicy
from agent.integration.infrastructure.scripted_model import ScriptedModel, call, handoff, say


def check(text):
    try:
        payload = json.loads(text)
    except ValueError:
        return OutputCheck(error="bukan JSON")
    return OutputCheck(payload) if payload.get("status") else OutputCheck(error="tanpa status")


def service(script, *, policy=None, tools=None, settings=None, fallback=None):
    runs = InMemoryRunRepository()
    tools = tools or InMemoryTools({"read_file": lambda c, _: "isi berkas", "write_file": lambda c, _: "tertulis"})
    model = ScriptedModel(script, fallback=fallback)
    deps = LoopDeps(model, tools, policy or StaticPolicy(), runs, FakeClock(), check, settings or LoopSettings())
    return ExecutionService(deps), runs, tools, model


def cmd(**over):
    base = dict(
        run_id="run-1",
        ticket_id="UX-1",
        flow="develop-tiket",
        skill="wire-states",
        role="prototyper",
        system="sistem",
        prompt="kerjakan",
        tools=("read_file", "write_file"),
        max_steps=6,
        token_limit=10_000,
        dry_run=True,
    )
    base.update(over)
    return StartRun(**base)


def test_tool_use_then_handoff_completes_the_run():
    svc, runs, tools, model = service([call("read_file", path="a.txt"), handoff(summary="beres")])
    out = svc.start(cmd())
    assert out.stop_reason == "completed" and out.handoff == {"status": "selesai", "summary": "beres"}
    assert out.steps == 2 and out.total_tokens == 80
    assert [c.name for c in tools.executed] == ["read_file"]
    # the second request carries the tool result back, wrapped as untrusted data
    result = model.requests[1].messages[2].tool_results[0]
    assert "isi berkas" in result.content and result.content.startswith("<data")
    assert [s.name for s in model.requests[0].tools] == ["read_file", "write_file"]


def test_policy_denial_is_returned_to_the_model_and_the_tool_is_not_executed():
    policy = StaticPolicy(
        lambda role, c: PolicyVerdict("deny", "di luar batas") if c.name == "write_file" else PolicyVerdict("allow")
    )
    svc, runs, tools, model = service([call("write_file", path="../x"), handoff()], policy=policy)
    out = svc.start(cmd())
    assert out.stop_reason == "completed" and tools.executed == []
    denied = model.requests[1].messages[2].tool_results[0]
    assert denied.denied and denied.is_error and "DITOLAK kebijakan izin: di luar batas" in denied.content


def test_repeated_denials_stop_the_run_with_policy_denied():
    policy = StaticPolicy(lambda role, c: PolicyVerdict("deny", "tidak boleh"))
    script = [call("write_file", id=f"c{i}", path="x") for i in range(5)]
    svc, runs, tools, _ = service(script, policy=policy, settings=LoopSettings(max_policy_denials=2))
    out = svc.start(cmd())
    assert out.stop_reason == "policy_denied" and out.steps == 2 and tools.executed == []


def test_max_steps_and_token_budget_stop_the_run():
    svc, *_ = service([call("read_file", id=f"c{i}", path="a") for i in range(9)])
    out = svc.start(cmd(max_steps=3))
    assert out.stop_reason == "max_steps" and out.steps == 3
    svc, *_ = service([call("read_file", id=f"c{i}", path="a", tokens=30) for i in range(9)])
    out = svc.start(cmd(token_limit=100))
    assert out.stop_reason == "token_budget" and out.total_tokens >= 100 and out.steps == 2


def test_model_failure_is_a_fatal_error():
    svc, runs, *_ = service([ModelError("tidak terjangkau")])
    out = svc.start(cmd())
    assert out.stop_reason == "fatal_error" and "tidak terjangkau" in out.detail
    assert isinstance(runs.logs["run-1"][-1], RunFailed)


def test_tool_exception_becomes_an_error_result():
    def boom(c, _):
        raise OSError("disk penuh")

    svc, runs, _, model = service([call("read_file", path="a"), handoff()], tools=InMemoryTools({"read_file": boom}))
    out = svc.start(cmd())
    assert out.stop_reason == "completed"
    assert "alat gagal: disk penuh" in model.requests[1].messages[2].tool_results[0].content


def test_invalid_final_answer_gets_one_correction_then_fails():
    svc, _, _, model = service([say("sudah selesai ya"), handoff()])
    out = svc.start(cmd())
    assert out.stop_reason == "completed" and out.steps == 2
    assert "belum berupa handoff yang valid" in model.requests[1].messages[2].text
    svc, *_ = service([say("teks"), say("teks lagi")])
    out = svc.start(cmd())
    assert out.stop_reason == "fatal_error" and "handoff tidak valid" in out.detail


def test_required_gate_pauses_before_any_model_call_and_resumes_after_approval():
    svc, runs, _, model = service([handoff()])
    out = svc.start(cmd(gates=(("situs-publik", "desain belum dirilis"),)))
    assert out.stop_reason == "gate_pending" and model.requests == []
    gate = out.pending_gate
    assert gate.kind == "situs-publik" and gate.gate_id == "run-1-g1" and gate.call is None
    assert svc.resume("run-1").stop_reason == "gate_pending"  # still waiting: nothing happens
    assert sum(isinstance(e, GateRequested) for e in runs.logs["run-1"]) == 1
    svc.decide_gate("run-1", gate.gate_id, approved=True, by="rina", note="boleh terbit")
    out = svc.resume("run-1")
    assert out.stop_reason == "completed"
    assert "Gerbang situs-publik: boleh terbit" in model.requests[0].messages[0].text


def test_rejected_required_gate_fails_the_run_without_calling_the_model():
    svc, _, _, model = service([handoff()])
    out = svc.start(cmd(gates=(("arah-konsep", "pilih arah"),)))
    svc.decide_gate("run-1", out.pending_gate.gate_id, approved=False, by="lead", note="belum")
    out = svc.resume("run-1")
    assert out.stop_reason == "policy_denied" and out.rejected_gate == "arah-konsep" and model.requests == []


def approval_policy():
    def rule(role, c):
        if c.name == "write_file" and str(c.arguments.get("path", "")).startswith("tokens/"):
            return PolicyVerdict("needs_approval", "token bersama", "token-komponen-bersama")
        return PolicyVerdict("allow")

    return StaticPolicy(rule)


def test_tool_gate_keeps_the_model_turn_and_executes_after_approval():
    script = [call("write_file", path="tokens/color.json", content="{}"), handoff()]
    svc, runs, tools, model = service(script, policy=approval_policy())
    out = svc.start(cmd())
    assert out.stop_reason == "gate_pending" and tools.executed == []
    assert out.pending_gate.kind == "token-komponen-bersama" and out.pending_gate.call["name"] == "write_file"
    svc.decide_gate("run-1", out.pending_gate.gate_id, approved=True, by="lead")
    out = svc.resume("run-1")
    assert out.stop_reason == "completed" and [c.name for c in tools.executed] == ["write_file"]
    assert len(model.requests) == 2  # the paused turn was not asked again


def test_tool_gate_rejection_is_a_denied_result_and_the_run_goes_on():
    script = [call("write_file", path="tokens/color.json", content="{}"), handoff(summary="pakai token lama")]
    svc, _, tools, model = service(script, policy=approval_policy())
    out = svc.start(cmd())
    svc.decide_gate("run-1", out.pending_gate.gate_id, approved=False, by="lead", note="pakai yang ada")
    out = svc.resume("run-1")
    assert out.stop_reason == "completed" and tools.executed == []
    assert "DITOLAK manusia: pakai yang ada" in model.requests[1].messages[2].tool_results[0].content


def test_interrupted_run_resumes_from_the_last_recorded_step():
    crash = RuntimeError("proses mati")
    svc, runs, tools, model = service(
        [call("read_file", id="a", path="a"), crash, call("read_file", id="b", path="b"), handoff()]
    )
    with pytest.raises(RuntimeError):
        svc.start(cmd())
    assert svc.outcome("run-1").stop_reason is None and svc.outcome("run-1").steps == 1
    out = svc.resume("run-1")
    assert out.stop_reason == "completed" and out.steps == 3
    assert [type(e).__name__ for e in runs.logs["run-1"]].count("StepCompleted") == 3
    assert [s.index for s in runs.logs["run-1"] if isinstance(s, StepCompleted)] == [0, 1, 2]


def test_context_is_compacted_near_the_limit_and_the_event_is_recorded():
    big = InMemoryTools({"read_file": lambda c, _: "x" * 4000})
    script = [call("read_file", id=f"c{i}", path="a") for i in range(5)] + [handoff()]
    settings = LoopSettings(context_limit_tokens=3000, compact_keep_steps=1)
    svc, runs, _, model = service(script, tools=big, settings=settings)
    out = svc.start(cmd(max_steps=10, token_limit=10**6))
    assert out.stop_reason == "completed"
    compactions = [e for e in runs.logs["run-1"] if isinstance(e, ContextCompacted)]
    assert compactions and compactions[-1].dropped >= 1
    last = model.requests[-1].messages
    dropped = [r for m in last for r in m.tool_results if "dibuang untuk menghemat konteks" in r.content]
    kept = [r for m in last for r in m.tool_results if "xxxx" in r.content]
    assert dropped and kept  # old results dropped, the newest kept


def test_starting_the_same_run_twice_is_refused():
    svc, *_ = service([handoff(), handoff()])
    svc.start(cmd())
    try:
        svc.start(cmd())
        raise AssertionError("harus ditolak")
    except Exception as error:  # noqa: BLE001
        assert "sudah ada" in str(error)


def test_human_rejections_do_not_stop_the_run_as_policy_denied():
    script = [call("write_file", id=f"c{i}", path="tokens/a.json", content="{}") for i in range(3)] + [handoff()]
    svc, _, tools, model = service(script, policy=approval_policy(), settings=LoopSettings(max_policy_denials=2))
    out = svc.start(cmd())
    for _ in range(3):
        svc.decide_gate("run-1", out.pending_gate.gate_id, approved=False, by="lead", note="pakai token lama")
        out = svc.resume("run-1")
    assert out.stop_reason == "completed" and tools.executed == []
    refused = model.requests[1].messages[2].tool_results[0]
    assert refused.by_human and refused.content == "DITOLAK manusia: pakai token lama"  # sent as is, not as tool data
