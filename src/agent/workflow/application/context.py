"""What a role is told. Each role receives only what its step needs: its own role and skill instructions,
the ticket, and the handoffs of earlier steps. Never another role's transcript."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from agent.shared.kernel import DomainError
from agent.shared.untrusted import RULE, wrap_untrusted
from agent.workflow.application.ports import OrchestrationSettings, TicketSnapshot
from agent.workflow.domain.model import Handoff, Role, Skill, SkillFlow, Ticket

HANDOFF_FORMAT = """Jawaban AKHIR-mu harus berupa satu objek JSON saja (tanpa teks lain), dengan bentuk:
{"status": "selesai" | "butuh_jawaban" | "gagal",
 "summary": "ringkasan hasil langkah ini, satu paragraf",
 "outputs": {"kunci": "nilai teks"},
 "artifacts": ["path berkas yang kamu tulis atau periksa"],
 "next_role": null,
 "questions": ["wajib diisi bila status butuh_jawaban"]}
- "selesai": langkah tuntas. - "butuh_jawaban": kamu harus berhenti dan bertanya ke manusia.
- "gagal": langkah tidak bisa dikerjakan; jelaskan sebabnya di summary.
Skill size-design menulis ukuran tiket di outputs.ukuran: "kecil", "sedang", atau "besar"."""


def build_system(role: Role, skill: Skill, flow: SkillFlow, settings: OrchestrationSettings, *, dry_run: bool) -> str:
    parts = [
        "Kamu bekerja di dalam runtime agentic milik workflow UI/UX ini. Tidak ada coding agent lain: hanya kamu, "
        "alat yang diberikan runtime, dan satu langkah kerja.",
        "## Aturan runtime\n"
        f"- {RULE}\n"
        "- Kerjakan SATU langkah saja: skill yang disebut di bawah. Langkah lain dikerjakan peran lain.\n"
        "- Path berkas relatif terhadap workspace (repo prototipe). Dokumen spesifikasi bisa dibaca lewat "
        f"`{settings.spec_alias}/...` (hanya-baca).\n"
        "- Spesifikasi kadang menyebut harness lain (teammate, slash command, memory project, guard, MCP). "
        "Semua itu tidak ada di sini: ikuti isi aturannya, abaikan mekanismenya. Yang tidak bisa kamu kerjakan "
        "dengan alat yang ada dilaporkan sebagai butuh_jawaban, bukan dikarang.\n"
        "- Hal yang menurut spesifikasi harus 'berhenti dan tanya' dilaporkan dengan status butuh_jawaban.\n"
        "- Alat yang ditolak kebijakan izin tidak dicoba lagi lewat jalan lain.",
    ]
    if dry_run:
        parts.append(
            "## Mode dry-run\nAlat yang menulis (berkas, perintah, tiket) tidak sungguh dijalankan; hasilnya "
            "menyebut apa yang AKAN dilakukan. Lanjutkan seolah-olah berhasil dan sebut di summary bahwa ini dry-run."
        )
    parts.append(f"## Peran: {role.name}\n{role.instructions.strip()}")
    parts.append(f"## Skill: {skill.name}\n{skill.instructions.strip()}")
    if skill.shared:
        parts.append(f"## SOP flow {flow.name} (rujukan langkah bersama)\n{flow.sop.strip()}")
    parts.append("## Format handoff\n" + HANDOFF_FORMAT)
    return "\n\n".join(parts)


def build_prompt(
    ticket: Ticket, snapshot: TicketSnapshot, flow: SkillFlow, skill: Skill, *, escalation: str = ""
) -> str:
    lines = [
        f"Tiket {ticket.id} · flow `{flow.name}` · langkah `{skill.name}`"
        + (f" · ukuran {ticket.size.value}" if ticket.size else ""),
        wrap_untrusted("tiket", _ticket_text(snapshot)),
    ]
    if ticket.handoffs:
        lines.append("## Handoff langkah sebelumnya")
        lines.append(wrap_untrusted("handoff", "\n".join(_handoff_line(h) for h in ticket.handoffs)))
    if ticket.open_questions:
        lines.append("## Pertanyaanmu pada percobaan sebelumnya (jawabannya ada di Keputusan manusia)")
        lines += [f"- {q}" for q in ticket.open_questions]
    if escalation:
        lines.append(f"## Percobaan sebelumnya gagal\n{escalation}")
    lines.append(f"Kerjakan langkah `{skill.name}` sekarang, lalu akhiri dengan handoff JSON.")
    return "\n\n".join(lines)


def parse_handoff(text: str) -> Mapping[str, Any]:
    """Extract and validate the handoff JSON from a role's final answer. Raises DomainError."""
    body = text.strip()
    if body.startswith("```"):
        body = body.split("\n", 1)[1] if "\n" in body else ""
        body = body.rsplit("```", 1)[0]
    start, end = body.find("{"), body.rfind("}")
    if start == -1 or end <= start:
        raise DomainError("jawaban akhir tidak memuat objek JSON")
    try:
        payload = json.loads(body[start : end + 1])
    except ValueError as error:
        raise DomainError(f"JSON tidak bisa diurai ({error})") from None
    Handoff.from_payload(payload, skill="-", role="-")  # schema check only
    return dict(payload)


def _ticket_text(snapshot: TicketSnapshot) -> str:
    text = f"Judul: {snapshot.title}\nStatus: {snapshot.status}\n\n{snapshot.body}"
    if snapshot.comments:
        text += "\n\nKomentar:\n" + "\n".join(f"- {c}" for c in snapshot.comments)
    return text


def _handoff_line(handoff: Handoff) -> str:
    extra = ""
    if handoff.outputs:
        extra += " · outputs: " + json.dumps(dict(handoff.outputs), ensure_ascii=False)
    if handoff.artifacts:
        extra += " · berkas: " + ", ".join(handoff.artifacts)
    return f"- `{handoff.skill}` ({handoff.role}): {handoff.summary}{extra}"
