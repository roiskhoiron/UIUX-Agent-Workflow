"""EpicRepository on the filesystem: one JSON file per epic, plus one handoff file per finished step."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from agent.shared.kernel import TicketId
from agent.workflow.domain.model import Epic, FlowState, Handoff, Ticket, TicketSize, TicketStatus


class FileEpicRepository:
    def __init__(self, epics_dir: Path) -> None:
        self._dir = epics_dir

    def get(self, epic_id: str) -> Epic | None:
        path = self._path(epic_id)
        if not path.is_file():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return Epic(data["id"], data["title"], [_ticket(t) for t in data["tickets"]])

    def save(self, epic: Epic) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        body = {"id": epic.id, "title": epic.title, "tickets": [_dump(t) for t in epic.tickets]}
        path = self._path(epic.id)
        temp = path.with_suffix(".json.tmp")
        temp.write_text(json.dumps(body, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(temp, path)  # atomic: a crash never leaves half an epic
        for ticket in epic.tickets:
            folder = self.handoff_dir(epic.id, ticket.id.value)
            for number, handoff in enumerate(ticket.handoffs, 1):
                file = folder / f"{number:02d}-{handoff.skill}.json"
                if not file.is_file():
                    folder.mkdir(parents=True, exist_ok=True)
                    file.write_text(
                        json.dumps(handoff.to_dict(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                    )

    def find_by_run(self, run_id: str) -> Epic | None:
        for epic_id in self.list_ids():
            epic = self.get(epic_id)
            if epic and any(t.current_run == run_id for t in epic.tickets):
                return epic
        return None

    def list_ids(self) -> list[str]:
        return sorted(p.stem for p in self._dir.glob("*.json")) if self._dir.is_dir() else []

    def handoff_dir(self, epic_id: str, ticket_id: str) -> Path:
        return self._dir / _safe(epic_id) / "handoffs" / ticket_id

    def _path(self, epic_id: str) -> Path:
        return self._dir / f"{_safe(epic_id)}.json"


def _safe(epic_id: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in epic_id).lstrip(".") or "epic"


def _dump(t: Ticket) -> dict[str, Any]:
    return {
        "id": t.id.value,
        "title": t.title,
        "body": t.body,
        "status": t.status.value,
        "size": t.size.value if t.size else None,
        "flow": t.flow,
        "flow_state": t.flow_state.value if t.flow_state else None,
        "position": t.position,
        "attempts": t.attempts,
        "current_run": t.current_run,
        "handoffs": [h.to_dict() for h in t.handoffs],
        "pending_gates": sorted(t.pending_gates),
        "open_questions": list(t.open_questions),
        "failure": t.failure,
    }


def _ticket(d: dict[str, Any]) -> Ticket:
    return Ticket(
        id=TicketId(d["id"]),
        title=d["title"],
        body=d.get("body", ""),
        status=TicketStatus(d.get("status", "Todo")),
        size=TicketSize(d["size"]) if d.get("size") else None,
        flow=d.get("flow"),
        flow_state=FlowState(d["flow_state"]) if d.get("flow_state") else None,
        position=d.get("position", 0),
        attempts=d.get("attempts", 0),
        current_run=d.get("current_run"),
        handoffs=[Handoff.from_dict(h) for h in d.get("handoffs", [])],
        pending_gates=set(d.get("pending_gates", [])),
        open_questions=list(d.get("open_questions", [])),
        failure=d.get("failure", ""),
    )
