"""The ticket tools the roles use. They speak to the ticket platform through its port."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from agent.execution.application.ports import ToolContext
from agent.execution.infrastructure.tools import Tool
from agent.execution.infrastructure.workspace import ToolError
from agent.shared.kernel import DomainError, TicketId
from agent.workflow.application.ports import TicketPlatformPort


def ticket_tools(platform: TicketPlatformPort, statuses: tuple[str, ...]) -> list[Tool]:
    def ticket_read(args: Mapping[str, Any], context: ToolContext) -> str:
        try:
            t = platform.read(TicketId(args.get("ticket_id") or context.ticket_id))
        except DomainError as error:
            raise ToolError(str(error)) from None
        comments = "\n".join(f"- {c}" for c in t.comments) or "(belum ada)"
        head = f"KODE: {t.id}\nJudul: {t.title}\nStatus: {t.status}\nUkuran: {t.size or '-'}"
        return f"{head}\n\n{t.body}\n\nKomentar:\n{comments}"

    def ticket_update(args: Mapping[str, Any], context: ToolContext) -> str:
        ticket_id = TicketId(context.ticket_id)  # a role only updates the ticket it is working on
        done = []
        try:
            if args.get("comment"):
                platform.add_comment(ticket_id, args["comment"])
                done.append("komentar ditambahkan")
            if args.get("status"):
                platform.update_status(ticket_id, args["status"])
                done.append(f"status menjadi {args['status']}")
        except DomainError as error:
            raise ToolError(str(error)) from None
        if not done:
            raise ToolError("isi 'status' atau 'comment'")
        return f"tiket {ticket_id}: " + ", ".join(done)

    return [
        Tool(
            "ticket_read",
            "Baca tiket: judul, status, isi, komentar. Tanpa ticket_id = tiket yang sedang dikerjakan.",
            {"type": "object", "properties": {"ticket_id": {"type": "string"}}, "additionalProperties": False},
            ticket_read,
        ),
        Tool(
            "ticket_update",
            "Tambah komentar dan/atau pindah status tiket yang sedang dikerjakan. Done tidak pernah oleh agen.",
            {
                "type": "object",
                "properties": {"status": {"type": "string", "enum": list(statuses)}, "comment": {"type": "string"}},
                "additionalProperties": False,
            },
            ticket_update,
            writes=True,
        ),
    ]
