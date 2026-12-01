"""Governance domain: what a role may do. Deny by default. Pure: paths are compared as text, never opened."""

from __future__ import annotations

import posixpath
import shlex
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from fnmatch import fnmatchcase
from typing import Any

from agent.shared.kernel import DomainError

READ_TOOLS = frozenset({"read_file", "list_dir", "search_text"})
WRITE_TOOL = "write_file"
COMMAND_TOOL = "run_command"
TICKET_UPDATE_TOOL = "ticket_update"
SPEC_PREFIX = "spec:"  # normalized form of a path inside the spec repository (read-only)
_SHELL_CHARS = set(";|&$`<>\n\\")
PROTECTED_NAMES = frozenset({".agent", ".git"})


class Effect(StrEnum):
    ALLOW = "allow"
    DENY = "deny"
    NEEDS_APPROVAL = "needs_approval"


@dataclass(frozen=True)
class Decision:
    effect: Effect
    reason: str = ""
    gate_kind: str = ""

    @staticmethod
    def allow() -> Decision:
        return Decision(Effect.ALLOW)

    @staticmethod
    def deny(reason: str) -> Decision:
        return Decision(Effect.DENY, reason)

    @staticmethod
    def needs_approval(gate_kind: str, reason: str) -> Decision:
        return Decision(Effect.NEEDS_APPROVAL, reason, gate_kind)


@dataclass(frozen=True)
class ApprovalRule:
    """Writing a path that matches `pattern` needs a human: a gate of `gate_kind`."""

    pattern: str
    gate_kind: str


@dataclass(frozen=True)
class PathScope:
    """The paths a role may write, relative to the workspace. Reads are allowed anywhere inside the
    workspace and inside the spec repository; nothing outside either is reachable."""

    write: tuple[str, ...] = ()
    approval: tuple[ApprovalRule, ...] = ()
    spec_aliases: tuple[str, ...] = ()

    def normalize(self, path: str) -> str:
        """Workspace-relative posix path, or 'spec:<path>' for the spec repository. Raises on escape."""
        if not isinstance(path, str) or not path.strip():
            raise DomainError("path kosong")
        raw = path.strip().replace("\\", "/")
        if "\x00" in raw:
            raise DomainError("path memuat karakter nol")
        for alias in self.spec_aliases:
            if raw == alias or raw.startswith(alias.rstrip("/") + "/"):
                inner = posixpath.normpath(raw[len(alias.rstrip("/")) :].lstrip("/") or ".")
                if inner.startswith(".."):
                    raise DomainError(f"path keluar dari repo spec: {path}")
                return SPEC_PREFIX + inner
        if raw.startswith(("/", "~")) or (len(raw) > 1 and raw[1] == ":"):
            raise DomainError(f"path harus relatif terhadap workspace: {path}")
        clean = posixpath.normpath(raw)
        if clean == ".." or clean.startswith("../"):
            raise DomainError(f"path keluar dari workspace: {path}")
        return clean

    def is_protected(self, normalized: str) -> bool:
        """Runtime state, git internals, and env files are off limits wherever they sit, also in the spec repository."""
        parts = normalized.removeprefix(SPEC_PREFIX).split("/")
        return any(p in PROTECTED_NAMES or p == ".env" or p.startswith(".env.") for p in parts)

    def can_write(self, normalized: str) -> bool:
        if normalized.startswith(SPEC_PREFIX) or self.is_protected(normalized):
            return False
        return any(fnmatchcase(normalized, p) for p in self.write)

    def approval_for(self, normalized: str) -> ApprovalRule | None:
        for rule in self.approval:
            if fnmatchcase(normalized, rule.pattern):
                return rule
        return None


@dataclass(frozen=True)
class RolePolicy:
    role: str
    tools: frozenset[str] = frozenset()
    scope: PathScope = field(default_factory=PathScope)
    commands: tuple[tuple[str, ...], ...] = ()  # allowed command prefixes, already split into words
    write_requires_approval: bool = False


@dataclass(frozen=True)
class PermissionPolicy:
    """Deny by default: an unknown role, an unlisted tool, or an unlisted path or command is refused."""

    roles: Mapping[str, RolePolicy]
    ticket_statuses: tuple[str, ...] = ("Todo", "In Progress", "Ready To Review")

    def tools_for(self, role: str) -> frozenset[str]:
        policy = self.roles.get(role)
        return policy.tools if policy else frozenset()

    def evaluate(self, role: str, tool: str, arguments: Mapping[str, Any]) -> Decision:
        policy = self.roles.get(role)
        if policy is None:
            return Decision.deny(f"peran '{role}' tidak punya kebijakan izin")
        if tool not in policy.tools:
            return Decision.deny(f"peran '{role}' tidak boleh memakai alat '{tool}'")
        try:
            if tool in READ_TOOLS:
                return self._read(policy, arguments)
            if tool == WRITE_TOOL:
                return self._write(policy, arguments)
            if tool == COMMAND_TOOL:
                return self._command(policy, arguments)
            if tool == TICKET_UPDATE_TOOL:
                return self._ticket_update(arguments)
        except DomainError as error:
            return Decision.deny(str(error))
        return Decision.allow()

    @staticmethod
    def _read(policy: RolePolicy, arguments: Mapping[str, Any]) -> Decision:
        normalized = policy.scope.normalize(str(arguments.get("path", ".")))
        if policy.scope.is_protected(normalized):
            return Decision.deny(f"'{normalized}' adalah state runtime, git, atau berkas rahasia: tidak dibaca agen")
        return Decision.allow()

    @staticmethod
    def _write(policy: RolePolicy, arguments: Mapping[str, Any]) -> Decision:
        normalized = policy.scope.normalize(str(arguments.get("path", "")))
        if normalized.startswith(SPEC_PREFIX):
            return Decision.deny("repo spec hanya-baca")
        if policy.scope.is_protected(normalized):
            return Decision.deny(f"'{normalized}' adalah state runtime, git, atau berkas rahasia: tidak ditulis agen")
        if not policy.scope.can_write(normalized):
            return Decision.deny(f"'{normalized}' di luar batas berkas peran '{policy.role}'")
        rule = policy.scope.approval_for(normalized)
        if rule is not None:
            return Decision.needs_approval(rule.gate_kind, f"menulis '{normalized}' butuh izin manusia")
        if policy.write_requires_approval:
            return Decision.needs_approval("tulis", f"peran '{policy.role}' menulis '{normalized}' hanya dengan izin")
        return Decision.allow()

    @staticmethod
    def _command(policy: RolePolicy, arguments: Mapping[str, Any]) -> Decision:
        command = str(arguments.get("command", ""))
        if not command.strip():
            return Decision.deny("perintah kosong")
        if _SHELL_CHARS & set(command):
            return Decision.deny("perintah memuat karakter shell (; | & $ ` < > \\): tulis satu perintah sederhana")
        try:
            words = tuple(shlex.split(command))
        except ValueError:
            return Decision.deny("perintah tidak bisa diurai")
        if not any(words[: len(prefix)] == prefix for prefix in policy.commands):
            return Decision.deny(f"perintah tidak ada di daftar izin peran '{policy.role}': {words[0]}")
        for word in words[1:]:
            for value in {word, word.partition("=")[2]} - {""}:  # also the value of --option=value
                if value.startswith(("/", "~")) or ".." in value.replace("\\", "/").split("/"):
                    return Decision.deny(f"argumen perintah keluar dari workspace: {word}")
        return Decision.allow()

    def _ticket_update(self, arguments: Mapping[str, Any]) -> Decision:
        status = arguments.get("status")
        if status is not None and status not in self.ticket_statuses:
            allowed = ", ".join(self.ticket_statuses)
            return Decision.deny(
                f"status '{status}' tidak diizinkan untuk agen (boleh: {allowed}); Done hanya oleh manusia"
            )
        return Decision.allow()
