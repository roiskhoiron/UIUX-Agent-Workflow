"""RunRepository on the filesystem: one append-only JSON-lines event log per run."""

from __future__ import annotations

import json
import os
from collections.abc import Callable, Sequence
from dataclasses import asdict, fields
from pathlib import Path
from typing import Any

from agent.execution.application.ports import RunEvent
from agent.execution.domain.events import EVENT_TYPES
from agent.shared.kernel import DomainError, RunId


class FileRunRepository:
    def __init__(self, runs_dir: Path, *, redact: Callable[[str], str] = lambda s: s) -> None:
        self._dir, self._redact = runs_dir, redact

    def path(self, run_id: RunId) -> Path:
        return self._dir / run_id.value / "events.jsonl"

    def append(self, run_id: RunId, events: Sequence[RunEvent]) -> None:
        if not events:
            return
        path = self.path(run_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = "".join(self._redact(json.dumps(_dump(e), ensure_ascii=False)) + "\n" for e in events)
        _drop_torn_tail(path)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(lines)
            handle.flush()
            os.fsync(handle.fileno())

    def load(self, run_id: RunId) -> list[RunEvent]:
        path = self.path(run_id)
        if not path.is_file():
            raise DomainError(f"log run {run_id} tidak ada")
        events: list[RunEvent] = []
        lines = path.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines, 1):
            if not line.strip():
                continue
            try:
                events.append(_revive(json.loads(line)))
            except (ValueError, KeyError, TypeError) as error:
                if number == len(lines):  # a write cut short by a crash: the step it belonged to is simply redone
                    break
                raise DomainError(f"log run {run_id} rusak di baris {number}: {error}") from None
        return events

    def exists(self, run_id: RunId) -> bool:
        return self.path(run_id).is_file()

    def list_ids(self) -> list[str]:
        if not self._dir.is_dir():
            return []
        return sorted(p.name for p in self._dir.iterdir() if (p / "events.jsonl").is_file())


def _drop_torn_tail(path: Path) -> None:
    """A crash can leave half a line at the end. load() ignores it; appending after it would glue the next
    event onto it and corrupt the log, so the half line is cut off first."""
    if not path.is_file():
        return
    data = path.read_bytes()
    if data and not data.endswith(b"\n"):
        with path.open("r+b") as handle:
            handle.truncate(data.rfind(b"\n") + 1)


def _dump(event: RunEvent) -> dict[str, Any]:
    return {"type": type(event).__name__, **asdict(event)}


def _revive(data: dict[str, Any]) -> RunEvent:
    cls = EVENT_TYPES[data["type"]]
    values = {}
    for f in fields(cls):
        if f.name not in data:
            continue  # a field added later keeps its default for older logs
        value = data[f.name]
        if isinstance(value, list):
            value = tuple(tuple(v) if isinstance(v, list) else v for v in value)
        values[f.name] = value
    event: RunEvent = cls(**values)
    return event
