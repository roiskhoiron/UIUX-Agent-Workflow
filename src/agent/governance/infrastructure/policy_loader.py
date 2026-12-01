"""Build the PermissionPolicy from the [policy] section of agent.toml."""

from __future__ import annotations

import shlex
from collections.abc import Mapping
from typing import Any

from agent.governance.domain.policy import ApprovalRule, PathScope, PermissionPolicy, RolePolicy

KNOWN_TOOLS = {"read_file", "list_dir", "search_text", "write_file", "run_command", "ticket_read", "ticket_update"}


def load_policy(config: Mapping[str, Any], *, spec_alias: str) -> tuple[PermissionPolicy, list[str]]:
    section: Mapping[str, Any] = config.get("policy", {})
    problems: list[str] = []
    default_tools = set(section.get("default_tools", []))
    approval = []
    for rule in section.get("approval", []):
        if not rule.get("pattern") or not rule.get("gate"):
            problems.append("agent.toml: [[policy.approval]] butuh pattern dan gate")
            continue
        approval.append(ApprovalRule(rule["pattern"], rule["gate"]))
    roles = {}
    for key in section:
        if key not in ("default_tools", "ticket_statuses", "approval", "roles"):
            problems.append(f"agent.toml: [policy] kunci tidak dikenal: {key}")
    for role, cfg in section.get("roles", {}).items():
        for key in cfg:
            if key not in ("tools", "write", "commands", "write_requires_approval"):
                problems.append(f"agent.toml: [policy.roles.{role}] kunci tidak dikenal: {key}")
        tools = default_tools | set(cfg.get("tools", []))
        for unknown in sorted(tools - KNOWN_TOOLS):
            problems.append(f"agent.toml: [policy.roles.{role}] alat tidak dikenal: {unknown}")
        commands = []
        for command in cfg.get("commands", []):
            try:
                words = tuple(shlex.split(command))
            except ValueError:
                words = ()
            if not words:
                problems.append(f"agent.toml: [policy.roles.{role}] perintah tidak bisa diurai: {command!r}")
                continue
            commands.append(words)
        if commands and "run_command" not in tools:
            problems.append(f"agent.toml: [policy.roles.{role}] punya commands tetapi tidak punya alat run_command")
        write = tuple(cfg.get("write", []))
        if write and "write_file" not in tools:
            problems.append(f"agent.toml: [policy.roles.{role}] punya write tetapi tidak punya alat write_file")
        for pattern in write:
            if pattern.startswith(("/", "~")) or ".." in pattern.split("/"):
                problems.append(
                    f"agent.toml: [policy.roles.{role}] pola write harus relatif di dalam workspace: {pattern}"
                )
        scope = PathScope(write=write, approval=tuple(approval), spec_aliases=(spec_alias,))
        roles[role] = RolePolicy(
            role,
            frozenset(tools & KNOWN_TOOLS),
            scope,
            tuple(commands),
            bool(cfg.get("write_requires_approval", False)),
        )
    statuses = tuple(section.get("ticket_statuses", ["Todo", "In Progress", "Ready To Review"]))
    if "Done" in statuses:
        problems.append("agent.toml: policy.ticket_statuses tidak boleh memuat Done (Done hanya oleh manusia)")
    return PermissionPolicy(roles, statuses), problems
