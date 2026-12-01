"""Local file-based ticket and docs platforms. No real platform API is called in this version.

A ticket is `<dir>/<KODE>.md`: flat frontmatter (judul, status, ukuran), then the body, then an optional
`## Komentar` section that the adapter appends to.
"""

from __future__ import annotations

from pathlib import Path

from agent.shared.kernel import DomainError, TicketId
from agent.workflow.application.ports import TicketSnapshot

COMMENTS = "## Komentar"


class LocalTicketPlatform:
    """Implements TicketPlatformPort."""

    def __init__(self, tickets_dir: Path) -> None:
        self._dir = tickets_dir

    def read(self, ticket_id: TicketId) -> TicketSnapshot:
        meta, body = self._load(ticket_id)
        text, _, comments = body.partition(COMMENTS)
        return TicketSnapshot(
            id=ticket_id.value,
            title=meta.get("judul") or ticket_id.value,
            body=text.strip(),
            status=meta.get("status", "Todo"),
            size=meta.get("ukuran") or None,
            comments=tuple(line[2:].strip() for line in comments.splitlines() if line.startswith("- ")),
        )

    def update_status(self, ticket_id: TicketId, status: str) -> None:
        meta, body = self._load(ticket_id)
        meta["status"] = status
        self._store(ticket_id, meta, body)

    def add_comment(self, ticket_id: TicketId, comment: str) -> None:
        meta, body = self._load(ticket_id)
        line = "- " + " ".join(comment.split())
        body = body.rstrip() + ("\n" if COMMENTS in body else f"\n\n{COMMENTS}\n") + line + "\n"
        self._store(ticket_id, meta, body)

    def _path(self, ticket_id: TicketId) -> Path:
        return self._dir / f"{ticket_id.value}.md"

    def _load(self, ticket_id: TicketId) -> tuple[dict[str, str], str]:
        path = self._path(ticket_id)
        if not path.is_file():
            raise DomainError(f"tiket {ticket_id} tidak ditemukan di {self._dir} (buat {path.name})")
        text = path.read_text(encoding="utf-8-sig")  # tolerate a byte-order mark from Windows editors
        meta: dict[str, str] = {}
        if text.startswith("---\n") and (end := text.find("\n---", 4)) != -1:
            for line in text[4:end].splitlines():
                key, sep, value = line.partition(":")
                if sep:
                    meta[key.strip()] = value.strip()
            text = text[end + 4 :]
        return meta, text.lstrip("\n")

    def _store(self, ticket_id: TicketId, meta: dict[str, str], body: str) -> None:
        head = "".join(f"{k}: {v}\n" for k, v in meta.items())
        self._path(ticket_id).write_text(f"---\n{head}---\n\n{body}", encoding="utf-8")


class LocalDocsPlatform:
    """Implements DocsPlatformPort: documents are files under `<dir>/<KODE>/`."""

    def __init__(self, docs_dir: Path) -> None:
        self._dir = docs_dir

    def publish(self, ticket_id: TicketId, name: str, content: str) -> str:
        base = (self._dir / ticket_id.value).resolve()
        target = (base / name).resolve()
        if base not in target.parents:
            raise DomainError(f"nama dokumen keluar dari folder tiket: {name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return str(target)
