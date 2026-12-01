"""The glossary is the contract between specs and code: every code name it lists must exist in src/."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SOURCE = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "src").rglob("*.py"))


def glossary_names():
    text = (REPO / "docs" / "glossary.md").read_text(encoding="utf-8")
    names = set()
    for line in text.splitlines():
        if line.startswith("| `"):
            names |= set(re.findall(r"`([A-Z][A-Za-z]+)`", line.split("|")[1]))
    names |= set(re.findall(r"`([A-Z][A-Za-z]+)`", text.split("## Domain events")[1].split("##")[0]))
    return names


def test_every_glossary_term_is_a_class_in_the_code():
    names = glossary_names()
    assert {"Run", "Step", "Ticket", "Epic", "Role", "SkillFlow", "Skill", "Handoff", "Gate", "Approval", "PermissionPolicy",
            "PathScope", "TokenBudget", "StopReason", "RunStarted", "GateRequested", "RunFailed"} <= names  # fmt: skip
    missing = sorted(n for n in names if not re.search(rf"^class {n}\b", SOURCE, re.M))
    assert missing == []


def test_stop_reasons_and_ports_named_in_the_mission_exist():
    for reason in ("completed", "max_steps", "token_budget", "gate_pending", "policy_denied", "fatal_error"):
        assert f'"{reason}"' in SOURCE
    for port in (
        "ModelPort",
        "ToolPort",
        "TicketPlatformPort",
        "DocsPlatformPort",
        "RunRepository",
        "EpicRepository",
        "Clock",
    ):
        assert re.search(rf"^class {port}\(Protocol\)", SOURCE, re.M), port
    for use_case in ("RunTicket", "ResumeRun", "ApproveGate", "RejectGate", "RunEpic", "ValidateConfig"):
        assert re.search(rf"^class {use_case}\b", SOURCE, re.M), use_case


def test_the_source_depends_on_no_agent_harness_or_framework():
    imports = set(re.findall(r"^\s*(?:from|import)\s+([a-zA-Z_][\w]*)", SOURCE, re.M))
    third_party = imports - {"agent", "__future__"} - set(__import__("sys").stdlib_module_names)
    assert third_party == {"anthropic"}  # the provider SDK, and nothing else
    files = [
        p
        for p in (REPO / "src").rglob("*.py")
        if re.search(r"^\s*(?:from|import)\s+anthropic\b", p.read_text(encoding="utf-8"), re.M)
    ]
    assert [p.relative_to(REPO).as_posix() for p in files] == [
        "src/agent/integration/infrastructure/anthropic_model.py"
    ]
    for forbidden in (
        "claude_code",
        "claude_agent_sdk",
        "langchain",
        "langgraph",
        "crewai",
        "autogen",
        "llama_index",
        "openai",
    ):
        assert forbidden not in imports
