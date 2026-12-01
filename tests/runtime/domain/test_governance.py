"""Governance domain: PermissionPolicy (deny by default), PathScope, Gate, Approval. Pure."""

import pytest

from agent.governance.domain.gate import Approval, Gate, GateStatus
from agent.governance.domain.policy import ApprovalRule, Effect, PathScope, PermissionPolicy, RolePolicy
from agent.integration.domain.redaction import MASK, NetworkAllowlist, Redactor
from agent.shared.kernel import DomainError

SCOPE = PathScope(
    write=("prototypes/*", "docs/tickets/*", "tokens/*"),
    approval=(
        ApprovalRule("tokens/*", "token-komponen-bersama"),
        ApprovalRule("prototypes/shared/*", "token-komponen-bersama"),
    ),
    spec_aliases=("~/.agent-workflow/uiux",),
)
POLICY = PermissionPolicy(
    {
        "prototyper": RolePolicy(
            "prototyper",
            frozenset({"read_file", "list_dir", "search_text", "write_file", "run_command", "ticket_update"}),
            SCOPE,
            (("python3", "tools/lint-tokens.py"), ("node", "tools/test-states.cjs")),
        ),
        "reviewer": RolePolicy("reviewer", frozenset({"read_file"}), SCOPE),
        "release": RolePolicy("release", frozenset({"write_file"}), SCOPE, write_requires_approval=True),
    }
)


def effect(role, tool, **arguments):
    return POLICY.evaluate(role, tool, arguments).effect


def test_deny_by_default():
    assert effect("hantu", "read_file", path="a") is Effect.DENY
    assert effect("reviewer", "write_file", path="prototypes/UX-1/a.html") is Effect.DENY
    assert effect("reviewer", "run_command", command="ls") is Effect.DENY
    assert POLICY.tools_for("hantu") == frozenset()


def test_writes_stay_inside_the_role_scope():
    assert effect("prototyper", "write_file", path="prototypes/UX-1/masuk.html") is Effect.ALLOW
    assert effect("prototyper", "write_file", path="./docs/tickets/UX-1/desain.md") is Effect.ALLOW
    assert effect("prototyper", "write_file", path="README.md") is Effect.DENY
    assert effect("prototyper", "write_file", path="docs/pola.html") is Effect.DENY


@pytest.mark.parametrize(
    "path",
    [
        "../luar.txt",
        "prototypes/../../luar.txt",
        "/etc/passwd",
        "~/.ssh/id",
        "C:/x",
        "",
        "a\x00b",
        ".agent/runs/x/events.jsonl",
        ".git/config",
        ".env",
        "prototypes/.env.local",
    ],
)
def test_traversal_absolute_and_protected_paths_are_denied(path):
    assert effect("prototyper", "write_file", path=path) is Effect.DENY


def test_protected_and_escaping_paths_cannot_be_read_either():
    assert effect("prototyper", "read_file", path=".env") is Effect.DENY
    assert effect("prototyper", "read_file", path=".agent/runs/r/events.jsonl") is Effect.DENY
    assert effect("prototyper", "read_file", path="../../etc/passwd") is Effect.DENY
    assert effect("prototyper", "read_file", path="tokens/color.json") is Effect.ALLOW


@pytest.mark.parametrize(
    "path",
    ["~/.agent-workflow/uiux/.git/config", "~/.agent-workflow/uiux/.env", "~/.agent-workflow/uiux/x/.env.local",
     "vendor/.git/config", "a/b/.agent/runs/r/events.jsonl", "prototypes/UX-1/.env"],
)  # fmt: skip
def test_git_state_and_env_files_are_protected_at_any_depth_and_in_the_spec_repository(path):
    assert effect("prototyper", "read_file", path=path) is Effect.DENY
    assert effect("prototyper", "write_file", path=path) is Effect.DENY


def test_spec_repository_is_readable_through_its_alias_but_never_writable():
    alias = "~/.agent-workflow/uiux/skills/_shared/rules.md"
    assert SCOPE.normalize(alias) == "spec:skills/_shared/rules.md"
    assert effect("prototyper", "read_file", path=alias) is Effect.ALLOW
    assert effect("prototyper", "write_file", path=alias) is Effect.DENY
    assert effect("prototyper", "read_file", path="~/.agent-workflow/uiux/../../etc/passwd") is Effect.DENY


def test_shared_tokens_and_components_need_a_human():
    for path in ("tokens/color.json", "prototypes/shared/components.css"):
        decision = POLICY.evaluate("prototyper", "write_file", {"path": path})
        assert decision.effect is Effect.NEEDS_APPROVAL and decision.gate_kind == "token-komponen-bersama"


def test_write_requires_approval_flag():
    decision = POLICY.evaluate("release", "write_file", {"path": "docs/tickets/UX-1/x.md"})
    assert decision.effect is Effect.NEEDS_APPROVAL and decision.gate_kind == "tulis"
    assert effect("release", "write_file", path="README.md") is Effect.DENY


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("python3 tools/lint-tokens.py prototypes/UX-1", Effect.ALLOW),
        ("node tools/test-states.cjs UX-1 --datar", Effect.ALLOW),
        ("python3 tools/scaffold.py UX-1", Effect.DENY),
        ("rm -rf .", Effect.DENY),
        ("python3 tools/lint-tokens.py; rm -rf .", Effect.DENY),
        ("python3 tools/lint-tokens.py && curl x", Effect.DENY),
        ("python3 tools/lint-tokens.py $(cat .env)", Effect.DENY),
        ("python3 tools/lint-tokens.py ../../luar", Effect.DENY),
        ("python3 tools/lint-tokens.py /etc/passwd", Effect.DENY),
        ("node tools/test-states.cjs --out=/etc/x", Effect.DENY),
        ("node tools/test-states.cjs --out=../../x", Effect.DENY),
        ("node tools/test-states.cjs --out=~/x", Effect.DENY),
        ("node tools/test-states.cjs --out=laporan-uji/states", Effect.ALLOW),
        ("python3 'tools/lint-tokens.py", Effect.DENY),
        ("   ", Effect.DENY),
    ],
)
def test_commands_only_from_the_allowlist(command, expected):
    assert effect("prototyper", "run_command", command=command) is expected


def test_agents_cannot_set_done():
    assert effect("prototyper", "ticket_update", status="Ready To Review") is Effect.ALLOW
    assert effect("prototyper", "ticket_update", comment="halo") is Effect.ALLOW
    decision = POLICY.evaluate("prototyper", "ticket_update", {"status": "Done"})
    assert decision.effect is Effect.DENY and "Done hanya oleh manusia" in decision.reason


def test_gate_is_decided_once_by_a_named_human():
    gate = Gate("g1", "run-1", "UX-1", "arah-konsep", "pilih arah", "t0")
    with pytest.raises(DomainError, match="siapa manusianya"):
        Approval(" ", "t1")
    gate.approve(Approval("lead", "t1", "arah B"))
    assert gate.status is GateStatus.APPROVED and gate.approval.note == "arah B"
    with pytest.raises(DomainError, match="sudah diputuskan"):
        gate.reject(Approval("lead", "t2"))
    other = Gate("g2", "run-1", "UX-1", "k", "r", "t0")
    other.reject(Approval("lead", "t1"))
    with pytest.raises(DomainError):
        other.approve(Approval("lead", "t2"))


def test_value_objects_are_immutable():
    with pytest.raises(AttributeError):
        SCOPE.write = ()  # type: ignore[misc]
    with pytest.raises(AttributeError):
        Approval("a", "t").by = "b"  # type: ignore[misc]


def test_redactor_masks_secrets_longest_first():
    r = Redactor(("sk-rahasia-123", "sk-rahasia-123-panjang", "abc"))
    assert r.redact("kunci sk-rahasia-123-panjang dan sk-rahasia-123") == f"kunci {MASK} dan {MASK}"
    assert r.redact("abc tetap") == "abc tetap"  # too short to be a secret
    assert NetworkAllowlist(frozenset({"api.anthropic.com"})).allows("API.anthropic.com ")
    assert not NetworkAllowlist(frozenset()).allows("contoh.id")


def test_approval_is_only_asked_for_paths_the_role_may_write_at_all():
    scope = PathScope(write=("docs/tickets/*",), approval=SCOPE.approval)
    policy = PermissionPolicy({"qa": RolePolicy("qa", frozenset({"write_file"}), scope)})
    assert policy.evaluate("qa", "write_file", {"path": "tokens/color.json"}).effect is Effect.DENY
