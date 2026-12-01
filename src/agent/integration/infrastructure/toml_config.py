"""Read agent.toml into Settings. Every problem is collected; nothing is silently defaulted to a guess."""

from __future__ import annotations

import tomllib
from dataclasses import fields
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from agent.integration.application.settings import (
    ConfigError,
    ModelSettings,
    PlatformSettings,
    RuntimeSettings,
    Settings,
)
from agent.integration.infrastructure.providers import provider_exists

SECTIONS = (
    "runtime", "model", "network", "secrets", "specs", "ticket_platform", "docs_platform", "project", "flows", "policy",
)  # fmt: skip
EFFORTS = ("", "low", "medium", "high", "xhigh", "max")


def load_settings(path: Path) -> Settings:
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError([f"berkas konfigurasi tidak ada: {path}"]) from None
    except tomllib.TOMLDecodeError as error:
        raise ConfigError([f"{path.name}: TOML tidak sah ({error})"]) from None
    problems: list[str] = [f"[{key}]: bagian tidak dikenal" for key in raw if key not in SECTIONS]
    runtime = _section(RuntimeSettings, raw.get("runtime", {}), "runtime", problems)
    model = _section(ModelSettings, _flat(raw.get("model", {})), "model", problems)
    network = raw.get("network", {})
    hosts = frozenset(str(h).lower() for h in network.get("allowed_hosts", []))
    settings = Settings(
        runtime=runtime,
        model=model,
        allowed_hosts=hosts,
        secret_env=tuple(str(s) for s in raw.get("secrets", {}).get("env", [])),
        ticket_platform=_section(PlatformSettings, raw.get("ticket_platform", {}), "ticket_platform", problems),
        docs_platform=_section(PlatformSettings, raw.get("docs_platform", {}), "docs_platform", problems),
        raw=raw,
    )
    problems += check_settings(settings)
    if problems:
        raise ConfigError(problems)
    return settings


def check_settings(s: Settings) -> list[str]:
    problems = []
    if not provider_exists(s.model.provider):
        problems.append(f"model.provider '{s.model.provider}' tidak punya adapter ({s.model.provider}_model.py)")
    if s.model.provider != "fake":
        if not s.model.model:
            problems.append("model.model kosong: sebut id model di agent.toml")
        host = urlsplit(s.model.base_url).hostname or ""
        if urlsplit(s.model.base_url).scheme != "https":
            problems.append("model.base_url harus https")
        if host not in s.allowed_hosts:
            problems.append(f"host model '{host}' tidak ada di network.allowed_hosts")
    if s.model.effort not in EFFORTS:
        problems.append(f"model.effort '{s.model.effort}' tidak dikenal (ada: {', '.join(e for e in EFFORTS if e)})")
    if s.model.fallbacks not in ("", "default"):
        problems.append('model.fallbacks hanya boleh "" atau "default"')
    for name in ("max_steps", "token_budget", "context_limit_tokens", "tool_output_limit", "command_timeout_seconds"):
        if getattr(s.runtime, name) <= 0:
            problems.append(f"runtime.{name} harus lebih dari 0")
    if s.runtime.retry_limit < 0 or s.runtime.compact_keep_steps < 1:
        problems.append("runtime.retry_limit minimal 0 dan runtime.compact_keep_steps minimal 1")
    if s.runtime.default_size not in ("kecil", "sedang", "besar"):
        problems.append("runtime.default_size harus kecil, sedang, atau besar")
    for label, platform in (("ticket_platform", s.ticket_platform), ("docs_platform", s.docs_platform)):
        if platform.kind != "local":
            problems.append(f"{label}.kind '{platform.kind}': versi ini hanya punya adapter 'local'")
        if not platform.dir or platform.dir.startswith(("/", "~")) or ".." in Path(platform.dir).parts:
            problems.append(f"{label}.dir harus path relatif di dalam workspace")
    return problems


def _flat(model: dict[str, Any]) -> dict[str, Any]:
    """[model.pricing] is folded into the model section."""
    flat = {k: v for k, v in model.items() if k != "pricing"}
    flat.update(model.get("pricing", {}))
    return flat


def _section(cls: Any, data: dict[str, Any], name: str, problems: list[str]) -> Any:
    known = {f.name: f for f in fields(cls)}
    values = {}
    for key, value in data.items():
        if key not in known:
            problems.append(f"{name}.{key}: kunci tidak dikenal")
            continue
        expected = known[key].type
        ok = isinstance(value, bool) if expected == "bool" else not isinstance(value, bool)
        if expected in ("int",) and not isinstance(value, int):
            ok = False
        if expected in ("str",) and not isinstance(value, str):
            ok = False
        if expected.startswith("float") and not isinstance(value, int | float):
            ok = False
        if not ok:
            problems.append(f"{name}.{key}: tipe nilai salah (harus {expected})")
            continue
        values[key] = float(value) if expected.startswith("float") else value
    return cls(**values)
