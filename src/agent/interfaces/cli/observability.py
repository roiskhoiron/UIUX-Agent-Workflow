"""Observability derived from the run event log: one JSON line per step, then a run summary."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from agent.execution.application.ports import RunEvent
from agent.execution.domain.events import (
    ContextCompacted,
    GateApproved,
    GateRejected,
    GateRequested,
    RunCompleted,
    RunFailed,
    RunStarted,
    StepCompleted,
)


def short(text: str, limit: int = 160) -> str:
    flat = " ".join(str(text).split())
    return flat if len(flat) <= limit else flat[: limit - 1] + "…"


def cost(input_tokens: int, output_tokens: int, pricing: tuple[float | None, float | None]) -> float | None:
    """Estimate in USD from the prices in agent.toml; None when no price is configured."""
    price_in, price_out = pricing
    if price_in is None or price_out is None:
        return None
    return round((input_tokens * price_in + output_tokens * price_out) / 1_000_000, 6)


def records(events: Sequence[RunEvent], pricing: tuple[float | None, float | None]) -> list[dict[str, Any]]:
    """One record per step and per gate event, then a summary. Every record carries the run id and role."""
    if not events or not isinstance(events[0], RunStarted):
        return []
    start = events[0]
    base = {
        "run_id": start.run_id,
        "ticket": start.ticket_id,
        "flow": start.flow,
        "skill": start.skill,
        "role": start.role,
    }
    out: list[dict[str, Any]] = []
    tokens_in = tokens_out = duration = steps = 0
    stop, detail, gates = "interrupted", "", 0
    for event in events[1:]:
        match event:
            case StepCompleted():
                steps += 1
                tokens_in += event.input_tokens
                tokens_out += event.output_tokens
                duration += event.duration_ms
                results = {r["call_id"]: r for r in event.tool_results}
                tools = [
                    {
                        "tool": c["name"],
                        "input": short(str({k: v for k, v in c["arguments"].items() if k != "content"})),
                        "output": short(results.get(c["id"], {}).get("content", "")),
                        "denied": bool(results.get(c["id"], {}).get("denied")),
                        "error": bool(results.get(c["id"], {}).get("is_error")),
                    }
                    for c in event.tool_calls
                ]
                out.append(
                    {
                        "type": "step",
                        **base,
                        "step": event.index,
                        "at": event.at,
                        "tools": tools,
                        "output": short(event.text),
                        "duration_ms": event.duration_ms,
                        "input_tokens": event.input_tokens,
                        "output_tokens": event.output_tokens,
                        "cost_usd": cost(event.input_tokens, event.output_tokens, pricing),
                    }
                )
            case GateRequested():
                gates += 1
                stop = "gate_pending"
                out.append(
                    {
                        "type": "gate_requested",
                        **base,
                        "gate": event.gate_id,
                        "kind": event.kind,
                        "reason": event.reason,
                        "at": event.at,
                    }
                )
            case GateApproved() | GateRejected():
                stop = "interrupted"
                kind = "gate_approved" if isinstance(event, GateApproved) else "gate_rejected"
                out.append(
                    {"type": kind, **base, "gate": event.gate_id, "by": event.by, "note": event.note, "at": event.at}
                )
            case ContextCompacted():
                out.append(
                    {
                        "type": "context_compacted",
                        **base,
                        "upto_step": event.upto_step,
                        "dropped": event.dropped,
                        "at": event.at,
                    }
                )
            case RunCompleted():
                stop = "completed"
            case RunFailed():
                stop, detail = event.stop_reason, event.detail
            case _:
                pass
    out.append(
        {
            "type": "summary",
            **base,
            "dry_run": start.dry_run,
            "stop_reason": stop,
            "detail": detail,
            "steps": steps,
            "gates": gates,
            "duration_ms": duration,
            "input_tokens": tokens_in,
            "output_tokens": tokens_out,
            "cost_usd": cost(tokens_in, tokens_out, pricing),
        }
    )
    return out
