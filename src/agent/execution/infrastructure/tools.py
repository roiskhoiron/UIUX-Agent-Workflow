"""Tool registry and the built-in tools. Each tool has a name, a description, a JSON schema, and an executor.

Input is validated against the schema before the executor runs. Large output is truncated, and says so.
In dry-run a writing tool is not executed: it reports what it would have done.
"""

from __future__ import annotations

import os
import re
import shlex
import subprocess
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agent.execution.application.ports import ToolCall, ToolContext, ToolResult, ToolSpec
from agent.execution.infrastructure.workspace import ToolError, Workspace

Executor = Callable[[Mapping[str, Any], ToolContext], str]
Redact = Callable[[str], str]
SKIP_DIRS = {".git", ".agent", "node_modules", "__pycache__"}
MAX_FILE_BYTES = 1_000_000
MAX_SEARCH_RESULTS = 500


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    input_schema: Mapping[str, Any]
    executor: Executor
    writes: bool = False  # True = has side effects; skipped in dry-run


class ToolRegistry:
    """Implements ToolPort."""

    def __init__(self, tools: Sequence[Tool], *, output_limit: int = 12_000, redact: Redact = lambda s: s) -> None:
        self._tools = {t.name: t for t in tools}
        self._limit, self._redact = output_limit, redact

    def names(self) -> list[str]:
        return sorted(self._tools)

    def specs(self, names: Sequence[str]) -> tuple[ToolSpec, ...]:
        return tuple(
            ToolSpec(t.name, t.description, t.input_schema)
            for n in sorted(names)
            if (t := self._tools.get(n)) is not None
        )

    def execute(self, call: ToolCall, context: ToolContext) -> ToolResult:
        tool = self._tools.get(call.name)
        if tool is None:
            return ToolResult(call.id, f"alat tidak dikenal: {call.name}", is_error=True)
        problems = validate(tool.input_schema, call.arguments)
        if problems:
            return ToolResult(call.id, "masukan tidak sah: " + "; ".join(problems), is_error=True)
        if tool.writes and context.dry_run:
            return ToolResult(call.id, f"[dry-run] {call.name} TIDAK dijalankan. Yang akan dilakukan: {_brief(call)}")
        try:
            output = tool.executor(call.arguments, context)
        except ToolError as error:
            return ToolResult(call.id, self._redact(str(error)), is_error=True)
        output = self._redact(output)
        if len(output) > self._limit:
            note = f"\n[terpotong: ditampilkan {self._limit} dari {len(output)} karakter]"
            return ToolResult(call.id, output[: self._limit] + note, truncated=True)
        return ToolResult(call.id, output)


def validate(schema: Mapping[str, Any], value: Any, where: str = "masukan") -> list[str]:
    """The small subset of JSON Schema the tools use: object, string, integer, boolean, enum, required."""
    kind = schema.get("type")
    if kind == "object":
        if not isinstance(value, Mapping):
            return [f"{where} harus objek"]
        properties: Mapping[str, Any] = schema.get("properties", {})
        problems = [f"'{k}' wajib diisi" for k in schema.get("required", []) if k not in value]
        if schema.get("additionalProperties") is False:
            problems += [f"'{k}' tidak dikenal" for k in value if k not in properties]
        for key, sub in properties.items():
            if key in value:
                problems += validate(sub, value[key], f"'{key}'")
        return problems
    checks = {"string": str, "integer": int, "boolean": bool}
    if kind in checks and (not isinstance(value, checks[kind]) or (kind == "integer" and isinstance(value, bool))):
        return [f"{where} harus bertipe {kind}"]
    if "enum" in schema and value not in schema["enum"]:
        return [f"{where} harus salah satu dari: {', '.join(map(str, schema['enum']))}"]
    return []


def _brief(call: ToolCall) -> str:
    parts = [f"{k}={str(v)[:80]!r}" for k, v in call.arguments.items() if k != "content"]
    if "content" in call.arguments:
        parts.append(f"content=<{len(str(call.arguments['content']))} karakter>")
    return ", ".join(parts)


def _obj(properties: dict[str, Any], required: Sequence[str] = ()) -> dict[str, Any]:
    return {"type": "object", "properties": properties, "required": list(required), "additionalProperties": False}


PATH = {"type": "string", "description": "Path relatif terhadap workspace; dokumen spesifikasi lewat aliasnya."}


def file_tools(ws: Workspace) -> list[Tool]:
    def read_file(args: Mapping[str, Any], _: ToolContext) -> str:
        target = ws.resolve_read(args["path"])
        if not target.is_file():
            raise ToolError(f"bukan berkas: {args['path']}")
        if target.stat().st_size > MAX_FILE_BYTES:
            raise ToolError(f"berkas terlalu besar (> {MAX_FILE_BYTES} byte): pakai search_text")
        try:
            return target.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raise ToolError(f"bukan berkas teks: {args['path']}") from None

    def list_dir(args: Mapping[str, Any], _: ToolContext) -> str:
        target = ws.resolve_read(args.get("path", "."))
        if not target.is_dir():
            raise ToolError(f"bukan folder: {args.get('path', '.')}")
        entries = sorted(p for p in target.iterdir() if p.name not in SKIP_DIRS)
        return "\n".join(p.name + ("/" if p.is_dir() else "") for p in entries) or "(kosong)"

    def search_text(args: Mapping[str, Any], _: ToolContext) -> str:
        try:
            pattern = re.compile(args["pattern"])
        except re.error as error:
            raise ToolError(f"pola regex tidak sah: {error}") from None
        base = ws.resolve_read(args.get("path", "."))
        limit, hits = min(max(int(args.get("max_results", 100)), 1), MAX_SEARCH_RESULTS), []
        files = [base] if base.is_file() else list(_walk(base))
        for file in files:
            if file.stat().st_size > MAX_FILE_BYTES:
                continue
            try:
                lines = file.read_text(encoding="utf-8").splitlines()
            except (UnicodeDecodeError, OSError):
                continue
            for number, line in enumerate(lines, 1):
                if pattern.search(line):
                    hits.append(f"{ws.relative(file)}:{number}: {line.strip()[:200]}")
                    if len(hits) >= limit:
                        return "\n".join(hits) + f"\n[berhenti di {limit} hasil]"
        return "\n".join(hits) or "(tidak ada yang cocok)"

    def write_file(args: Mapping[str, Any], _: ToolContext) -> str:
        target = ws.resolve_write(args["path"])
        if target.is_dir():
            raise ToolError(f"itu folder: {args['path']}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(args["content"], encoding="utf-8")
        return f"tertulis: {ws.relative(target)} ({len(args['content'])} karakter)"

    return [
        Tool("read_file", "Baca satu berkas teks.", _obj({"path": PATH}, ["path"]), read_file),
        Tool("list_dir", "Daftar isi satu folder.", _obj({"path": PATH}), list_dir),
        Tool(
            "search_text",
            "Cari baris yang cocok dengan pola regex di satu berkas atau folder.",
            _obj({"pattern": {"type": "string"}, "path": PATH, "max_results": {"type": "integer"}}, ["pattern"]),
            search_text,
        ),
        Tool(
            "write_file",
            "Tulis (timpa) satu berkas teks di dalam workspace. Hanya di batas berkas peranmu.",
            _obj({"path": PATH, "content": {"type": "string"}}, ["path", "content"]),
            write_file,
            writes=True,
        ),
    ]


def _walk(base: Path) -> Iterator[Path]:
    for root, dirs, files in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            yield Path(root) / name


def command_tool(ws: Workspace, *, timeout_seconds: int) -> Tool:
    def run_command(args: Mapping[str, Any], _: ToolContext) -> str:
        try:
            words = shlex.split(args["command"])
        except ValueError as error:
            raise ToolError(f"perintah tidak bisa diurai: {error}") from None
        if not words:
            raise ToolError("perintah kosong")
        # No shell, and a minimal environment: secrets of the runtime never reach the child process.
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": os.environ.get("HOME", ""),
            "LANG": os.environ.get("LANG", "C.UTF-8"),
            "UIUX_WORKFLOW_DIR": str(ws.spec_root),
        }
        try:
            done = subprocess.run(  # noqa: S603 - the command passed the allowlist of the permission policy
                words, cwd=ws.root, env=env, capture_output=True, text=True, timeout=timeout_seconds, check=False
            )
        except FileNotFoundError:
            raise ToolError(f"program tidak ditemukan: {words[0]}") from None
        except subprocess.TimeoutExpired:
            raise ToolError(f"perintah melewati batas waktu {timeout_seconds} detik") from None
        return f"exit {done.returncode}\n{done.stdout}" + (f"\n[stderr]\n{done.stderr}" if done.stderr else "")

    return Tool(
        "run_command",
        "Jalankan satu perintah dari daftar izin peranmu, di akar workspace. Tanpa shell: tanpa pipa atau pengalihan.",
        _obj({"command": {"type": "string"}}, ["command"]),
        run_command,
        writes=True,
    )
