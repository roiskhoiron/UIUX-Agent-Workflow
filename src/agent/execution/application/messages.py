"""Build the model conversation from a Run. Deterministic: the same events give the same messages."""

from __future__ import annotations

from agent.execution.application.ports import Message, ToolResult
from agent.execution.domain.model import Run
from agent.shared.untrusted import wrap_untrusted

DROPPED = "[hasil alat dibuang untuk menghemat konteks; panggil ulang alatnya bila isinya masih diperlukan]"


def build_messages(run: Run) -> tuple[Message, ...]:
    messages = [Message("user", run.prompt + _human_decisions(run))]
    for step in run.steps:
        messages.append(Message("assistant", step.text, step.tool_calls, provider_content=step.provider_content))
        if step.tool_results or step.feedback:
            compacted = step.index <= run.compacted_upto
            results = tuple(_for_model(r, compacted) for r in step.tool_results)
            messages.append(Message("user", step.feedback, tool_results=results))
    return tuple(messages)


def estimate_tokens(run: Run) -> int:
    """Rough size of the next request: about four characters per token."""
    chars = len(run.system)
    for message in build_messages(run):
        chars += len(message.text)
        chars += sum(len(str(c.arguments)) + len(c.name) for c in message.tool_calls)
        chars += sum(len(r.content) for r in message.tool_results)
    return chars // 4


def _for_model(result: ToolResult, compacted: bool) -> ToolResult:
    if compacted:
        return ToolResult(result.call_id, DROPPED, result.is_error, result.denied, True)
    if result.denied:
        return result  # written by the runtime itself, not by a tool
    return ToolResult(
        result.call_id, wrap_untrusted("alat", result.content), result.is_error, result.denied, result.truncated
    )


def _human_decisions(run: Run) -> str:
    """Notes a human wrote when approving a gate before the first step are context for the role."""
    notes = [f"- Gerbang {kind}: {note}" for kind, note in run.decision_notes.items() if kind in run.gate_decisions]
    return ("\n\n## Keputusan manusia\n" + "\n".join(notes)) if notes else ""
