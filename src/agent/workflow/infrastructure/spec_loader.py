"""Load roles, skills, and flows from the existing spec files. Nothing about them is hardcoded here.

Sources: agents/*.md (roles), skills/*/SKILL.md (skills and flow SOPs), skills/_shared/skillset.md (which skills
each flow runs, in order, and the shared steps). agent.toml adds only what the specs do not state in a form a
program can read: who runs each shared step, which sizes a step applies to, and where the gates sit.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from agent.workflow.application.ports import Catalog, LoadResult
from agent.workflow.domain.model import FlowStep, GateSpec, Role, Skill, SkillFlow, TicketSize

_NAME = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
_SKILL_REF = re.compile(rf"`({_NAME})`(†)?")
_FLOW_REF = re.compile(rf"`/({_NAME})")
_ROLE_NAME = re.compile(r"^Kamu \*\*([^*]+)\*\*", re.M)
_ROLE_LINE = re.compile(r"\*\*Peran \(tim\):\*\*([^·\n]*)")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Flat `key: value` frontmatter between two '---' lines, and the body after it."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end == -1:
        return {}, text
    meta = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip():
            meta[key.strip()] = value.strip()
    return meta, text[end + 4 :].lstrip("\n")


class SpecLoader:
    """Implements SpecSource."""

    def __init__(self, spec_root: Path, config: Mapping[str, Any]) -> None:
        self._root = spec_root
        specs = config.get("specs", {})
        self._roles_dir = spec_root / specs.get("roles_dir", "agents")
        self._skills_dir = spec_root / specs.get("skills_dir", "skills")
        self._skillset = spec_root / specs.get("skillset", "skills/_shared/skillset.md")
        self._flows_cfg: Mapping[str, Any] = config.get("flows", {})
        self._project: Mapping[str, Any] = config.get("project", {})

    def load(self) -> LoadResult:
        problems: list[str] = []
        roles = self._roles(problems)
        flow_skills, shared = self._skillset_tables(problems)
        skills, sops = self._skills(roles, set(flow_skills), problems)
        for name, text in shared.items():
            if name in skills:
                problems.append(f"skillset.md: langkah bersama '{name}' juga punya folder skill")
            skills[name] = Skill(name, text, text, shared=True)
        flows = {}
        for flow_name, names in flow_skills.items():
            flow = self._flow(flow_name, names, skills, sops, problems)
            if flow is not None:
                flows[flow_name] = flow
        for name in self._flows_cfg:
            if name not in flow_skills:
                problems.append(f"agent.toml: [flows.{name}] tidak ada di tabel flow skillset.md")
        return LoadResult(Catalog(roles, skills, flows), tuple(problems))

    # ---- roles --------------------------------------------------------------------------------

    def _roles(self, problems: list[str]) -> dict[str, Role]:
        roles: dict[str, Role] = {}
        if not self._roles_dir.is_dir():
            problems.append(f"folder peran tidak ada: {self._roles_dir}")
            return roles
        for path in sorted(self._roles_dir.glob("*.md")):
            meta, body = parse_frontmatter(path.read_text(encoding="utf-8-sig"))
            name = meta.get("name", "")
            if name != path.stem:
                problems.append(f"{path.name}: frontmatter name '{name}' tidak sama dengan nama berkas")
                continue
            if not meta.get("description") or not body.strip():
                problems.append(f"{path.name}: description atau isi kosong")
                continue
            display = _ROLE_NAME.search(body)
            roles[name] = Role(name, display.group(1).strip() if display else name, meta["description"], body)
        return roles

    # ---- skillset.md --------------------------------------------------------------------------

    def _skillset_tables(self, problems: list[str]) -> tuple[dict[str, list[str]], dict[str, str]]:
        """-> ({flow: [skill, ...] in order}, {shared step: definition})"""
        if not self._skillset.is_file():
            problems.append(f"skillset tidak ada: {self._skillset}")
            return {}, {}
        text = self._skillset.read_text(encoding="utf-8")
        flows: dict[str, list[str]] = {}
        shared: dict[str, str] = {}
        marked: set[str] = set()
        in_shared = False
        for line in text.splitlines():
            if line.startswith("## "):
                in_shared = line.lower().startswith("## langkah bersama")
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not line.startswith("|") or len(cells) < 2:
                continue
            if in_shared:
                ref = _SKILL_REF.fullmatch(cells[0])
                if ref:
                    shared[ref.group(1)] = f"{cells[1]} (rujukan: {cells[2]})" if len(cells) > 2 else cells[1]
                continue
            names = _FLOW_REF.findall(cells[0])
            if names and not flows.keys() & set(names):
                steps = _SKILL_REF.findall(cells[1])
                marked |= {name for name, dagger in steps if dagger}
                for flow in names:
                    flows[flow] = [name for name, _ in steps]
        for name in sorted(marked - set(shared)):
            problems.append(f"skillset.md: langkah bersama '{name}' (†) tidak didefinisikan di tabel Langkah bersama")
        if not flows:
            problems.append("skillset.md: tabel flow tidak ditemukan")
        return flows, shared

    # ---- skills -------------------------------------------------------------------------------

    def _skills(
        self, roles: Mapping[str, Role], flow_names: set[str], problems: list[str]
    ) -> tuple[dict[str, Skill], dict[str, tuple[str, str]]]:
        skills: dict[str, Skill] = {}
        sops: dict[str, tuple[str, str]] = {}
        by_display = sorted(((r.name.lower(), r.id) for r in roles.values()), key=lambda p: -len(p[0]))
        for path in sorted(self._skills_dir.glob("*/SKILL.md")):
            folder = path.parent.name
            if folder.startswith("_"):
                continue
            meta, body = parse_frontmatter(path.read_text(encoding="utf-8-sig"))
            if meta.get("name") != folder:
                problems.append(f"skills/{folder}/SKILL.md: frontmatter name '{meta.get('name', '')}' bukan '{folder}'")
                continue
            if not meta.get("description") or not body.strip():
                problems.append(f"skills/{folder}/SKILL.md: description atau isi kosong")
                continue
            if folder in flow_names:
                sops[folder] = (meta["description"], body)
                continue
            skills[folder] = Skill(folder, meta["description"], body, default_role=_default_role(body, by_display))
        return skills, sops

    # ---- flows --------------------------------------------------------------------------------

    def _flow(
        self,
        name: str,
        names: list[str],
        skills: Mapping[str, Skill],
        sops: Mapping[str, tuple[str, str]],
        problems: list[str],
    ) -> SkillFlow | None:
        cfg: Mapping[str, Any] = self._flows_cfg.get(name, {})
        where = f"flow {name}"
        if name not in sops:
            problems.append(f"{where}: skills/{name}/SKILL.md tidak ada")
            return None
        for key in cfg:
            if key not in ("lead", "step_roles", "sizes", "gates"):
                problems.append(f"agent.toml: [flows.{name}] kunci tidak dikenal: {key}")
        lead = cfg.get("lead")
        if not lead:
            problems.append(f"agent.toml: [flows.{name}] butuh 'lead' (peran yang memimpin flow)")
            return None
        step_roles: Mapping[str, str] = cfg.get("step_roles", {})
        sizes_cfg: Mapping[str, list[str]] = cfg.get("sizes", {})
        for key in (*step_roles, *sizes_cfg):
            if key not in names:
                problems.append(f"agent.toml: [flows.{name}] menyebut '{key}' yang bukan langkah flow ini")
        gates: dict[str, list[GateSpec]] = {}
        for gate in cfg.get("gates", []):
            before = gate.get("before", "")
            if before not in names or not gate.get("kind") or not gate.get("reason"):
                problems.append(f"agent.toml: gate di [flows.{name}] butuh before (langkah flow ini), kind, dan reason")
                continue
            if "when" in gate and not self._condition(gate["when"], f"gate {gate['kind']} di {where}", problems):
                continue
            gates.setdefault(before, []).append(
                GateSpec(gate["kind"], gate["reason"], _sizes(gate.get("sizes"), where, problems))
            )
        steps = []
        for skill_name in names:
            skill = skills.get(skill_name)
            if skill is None:
                problems.append(f"{where}: skill '{skill_name}' tidak punya SKILL.md dan bukan langkah bersama")
                continue
            role = step_roles.get(skill_name) or (lead if skill.shared else skill.default_role) or lead
            steps.append(
                FlowStep(
                    skill_name,
                    role,
                    _sizes(sizes_cfg.get(skill_name), where, problems),
                    tuple(gates.get(skill_name, ())),
                )
            )
        if not steps:
            return None
        description, sop = sops[name]
        return SkillFlow(name, description, sop, tuple(steps))

    def _condition(self, expression: str, where: str, problems: list[str]) -> bool:
        """`when = "project.<key>"`: the gate exists only while that project setting is true."""
        section, _, key = str(expression).partition(".")
        if section != "project" or key not in self._project or not isinstance(self._project[key], bool):
            problems.append(f"agent.toml: {where}: when '{expression}' harus menunjuk nilai boolean di [project]")
            return False
        return bool(self._project[key])


def _default_role(body: str, by_display: list[tuple[str, str]]) -> str | None:
    """The first role named on the skill's `**Peran (tim):**` line."""
    line = _ROLE_LINE.search(body)
    if not line:
        return None
    text = line.group(1).lower()
    found = [(text.find(display), role) for display, role in by_display if display in text]
    return min(found)[1] if found else None


def _sizes(values: list[str] | None, where: str, problems: list[str]) -> frozenset[TicketSize] | None:
    if values is None:
        return None
    try:
        return frozenset(TicketSize(v) for v in values)
    except ValueError:
        problems.append(f"agent.toml: {where}: ukuran harus dari kecil, sedang, besar (dapat: {values})")
        return None
