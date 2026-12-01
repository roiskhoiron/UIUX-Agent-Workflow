"""The agent loop: model -> tool_use -> policy check -> execute -> tool_result -> record event -> repeat,
until a StopReason. Hand-written and kept short on purpose."""

from __future__ import annotations

from dataclasses import dataclass

from agent.execution.application.messages import build_messages, estimate_tokens
from agent.execution.application.ports import (
    LoopSettings,
    ModelError,
    ModelPort,
    ModelRequest,
    OutputContract,
    PolicyPort,
    PolicyVerdict,
    RunRepository,
    ToolContext,
    ToolPort,
)
from agent.execution.domain.model import Run, StopReason, ToolCall, ToolResult, Turn
from agent.shared.kernel import Clock


@dataclass(frozen=True)
class LoopDeps:
    model: ModelPort
    tools: ToolPort
    policy: PolicyPort
    runs: RunRepository
    clock: Clock
    check_output: OutputContract
    settings: LoopSettings = LoopSettings()


def run_agent_loop(run: Run, deps: LoopDeps) -> Run:
    """Advance the run until it stops or waits at a gate. Safe to call again on a replayed run."""
    while True:
        deps.runs.append(run.id, run.pull_events())  # every change is on disk before the next action
        if run.stop_reason is not None:  # completed, failed, or waiting for a human
            return run
        now = deps.clock.now()

        if kind := run.rejected_required_gate():
            run.fail(StopReason.POLICY_DENIED, f"Gate '{kind}' ditolak manusia", at=now)
            continue
        if gate := run.next_required_gate():
            run.request_gate(gate_id=_gate_id(run), kind=gate[0], reason=gate[1], at=now)
            continue

        started = deps.clock.monotonic_ms()
        turn = run.turn  # set when the run paused at a gate in the middle of a model turn
        if turn is None:
            if limit := run.limit_reached():
                run.fail(limit, f"berhenti setelah {len(run.steps)} langkah dan {run.total_tokens} token", at=now)
                continue
            _compact_if_needed(run, deps)
            try:
                response = deps.model.complete(_request(run, deps))
            except ModelError as error:
                run.fail(StopReason.FATAL_ERROR, f"model: {error}", at=now)
                continue
            turn = Turn(
                response.text,
                response.tool_calls,
                (),
                response.input_tokens,
                response.output_tokens,
                tuple(dict(b) for b in response.provider_content),
            )

        if turn.tool_calls:
            turn, waiting = _run_tools(run, turn, deps)
            if waiting is not None:
                call, verdict = waiting
                run.request_gate(
                    gate_id=_gate_id(run), kind=verdict.gate_kind, reason=verdict.reason, at=now, turn=turn,
                    call_id=call.id,
                )  # fmt: skip
                continue
            run.add_step(turn, duration_ms=deps.clock.monotonic_ms() - started, at=deps.clock.now())
            if run.denials >= deps.settings.max_policy_denials:
                run.fail(StopReason.POLICY_DENIED, f"{run.denials} panggilan alat ditolak kebijakan izin", at=now)
            continue

        _finish(run, turn, deps, duration_ms=deps.clock.monotonic_ms() - started)


def _run_tools(run: Run, turn: Turn, deps: LoopDeps) -> tuple[Turn, tuple[ToolCall, PolicyVerdict] | None]:
    """Policy check, then execute. Stops at the first call that needs a human who has not decided yet."""
    context = ToolContext(run.id.value, run.ticket_id.value, run.role, run.dry_run)
    for call in turn.remaining_calls():
        verdict = deps.policy.check(run.role, call)
        decided = run.call_decisions.get(call.id)
        if verdict.effect == "needs_approval" and decided is None:
            return turn, (call, verdict)
        if verdict.effect == "deny":
            result = _denied(call, f"DITOLAK kebijakan izin: {verdict.reason}")
        elif decided is False:
            note = run.decision_notes.get(call.id, "")
            result = _denied(call, "DITOLAK manusia" + (f": {note}" if note else ""), by_human=True)
        else:
            try:
                result = deps.tools.execute(call, context)
            except Exception as error:  # noqa: BLE001 - a tool failure is a result for the model, not a crash
                result = ToolResult(call.id, f"alat gagal: {error}", is_error=True)
        turn = turn.with_result(result)
    return turn, None


def _finish(run: Run, turn: Turn, deps: LoopDeps, *, duration_ms: int) -> None:
    """The model answered without tool calls: that answer must be a valid handoff."""
    now = deps.clock.now()
    check = deps.check_output(turn.text)
    if check.payload is not None:
        run.add_step(turn, duration_ms=duration_ms, at=now)
        run.produce_handoff(check.payload, at=now)
        run.complete(at=now)
        return
    invalid_so_far = sum(1 for s in run.steps if s.feedback)
    if invalid_so_far + 1 >= deps.settings.max_invalid_outputs:
        run.add_step(turn, duration_ms=duration_ms, at=now)
        run.fail(StopReason.FATAL_ERROR, f"handoff tidak valid: {check.error}", at=now)
        return
    feedback = f"Jawaban akhirmu belum berupa handoff yang valid: {check.error}. Kirim ulang hanya objek JSON handoff."
    run.add_step(turn, feedback=feedback, duration_ms=duration_ms, at=now)


def _compact_if_needed(run: Run, deps: LoopDeps) -> None:
    """Near the context limit, drop the tool results of old steps and record that it happened."""
    settings = deps.settings
    if estimate_tokens(run) < settings.context_limit_tokens * settings.compact_at:
        return
    upto = len(run.steps) - settings.compact_keep_steps - 1
    if upto <= run.compacted_upto:
        return
    dropped = sum(len(s.tool_results) for s in run.steps if run.compacted_upto < s.index <= upto)
    run.record_compaction(upto_step=upto, dropped=dropped, at=deps.clock.now())


def _request(run: Run, deps: LoopDeps) -> ModelRequest:
    return ModelRequest(
        system=run.system,
        messages=build_messages(run),
        tools=deps.tools.specs(run.tools),
        max_output_tokens=deps.settings.max_output_tokens,
        history_edited=run.compacted_upto >= 0,
    )


def _denied(call: ToolCall, message: str, *, by_human: bool = False) -> ToolResult:
    return ToolResult(call.id, message, is_error=True, denied=True, by_human=by_human)


def _gate_id(run: Run) -> str:
    return f"{run.id.value}-g{run.gate_count + 1}"
