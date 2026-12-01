"""The directories tools may touch. Paths are resolved through symlinks before any access."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PROTECTED_NAMES = {".agent", ".git"}


class ToolError(Exception):
    """A tool could not do what was asked. The message goes back to the model."""


@dataclass(frozen=True)
class Workspace:
    root: Path  # the prototype repo the agent works in
    spec_root: Path  # the spec repository, read-only
    spec_alias: str = "~/.agent-workflow/uiux"

    def resolve_read(self, path: str) -> Path:
        raw = path.strip().replace("\\", "/")
        alias = self.spec_alias.rstrip("/")
        if raw == alias or raw.startswith(alias + "/"):
            return self._guarded(self.spec_root, raw[len(alias) :].lstrip("/") or ".", "repo spec")
        return self._guarded(self.root, raw, "workspace")

    def resolve_write(self, path: str) -> Path:
        return self._guarded(self.root, path.strip().replace("\\", "/"), "workspace")

    def relative(self, target: Path) -> str:
        for base, prefix in ((self.root, ""), (self.spec_root, self.spec_alias.rstrip("/") + "/")):
            try:
                return prefix + target.resolve().relative_to(base.resolve()).as_posix()
            except ValueError:
                continue
        return target.name

    def _guarded(self, base: Path, raw: str, label: str) -> Path:
        target = self._inside(base, raw, label)
        parts = set(target.relative_to(base.resolve()).parts)
        if parts & PROTECTED_NAMES or any(p == ".env" or p.startswith(".env.") for p in parts):
            raise ToolError(f"'{raw}' adalah state runtime, git, atau berkas rahasia")
        return target

    @staticmethod
    def _inside(base: Path, raw: str, label: str) -> Path:
        if not raw or "\x00" in raw:
            raise ToolError("path kosong atau tidak sah")
        if raw.startswith(("/", "~")):
            raise ToolError(f"path harus relatif terhadap {label}: {raw}")
        root = base.resolve()
        target = (root / raw).resolve()  # follows symlinks, so a link pointing outside is caught here
        if target != root and root not in target.parents:
            raise ToolError(f"path keluar dari {label}: {raw}")
        return target
