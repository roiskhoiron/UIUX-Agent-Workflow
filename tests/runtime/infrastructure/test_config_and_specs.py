"""Config and spec loaders: the real specs of this repository load cleanly, and broken ones are reported."""

from pathlib import Path

import pytest

from agent.governance.domain.policy import Effect
from agent.governance.infrastructure.policy_loader import load_policy
from agent.integration.application.settings import ConfigError
from agent.integration.infrastructure.toml_config import load_settings
from agent.workflow.domain.model import TicketSize
from agent.workflow.infrastructure.spec_loader import SpecLoader, parse_frontmatter

REPO = Path(__file__).resolve().parents[3]


@pytest.fixture(scope="module")
def settings():
    return load_settings(REPO / "agent.toml")


@pytest.fixture(scope="module")
def loaded(settings):
    return SpecLoader(REPO, settings.raw).load()


def test_the_real_specs_load_without_problems(loaded):
    assert loaded.problems == ()
    catalog = loaded.catalog
    assert len(catalog.roles) == 13 and catalog.roles["qa"].name == "QA"
    assert "Kamu **Prototyper**" in catalog.roles["prototyper"].instructions
    khas = [s for s in catalog.skills.values() if not s.shared]
    assert len(khas) == 38 and sum(s.shared for s in catalog.skills.values()) == 16
    assert sorted(catalog.flows) == ["audit-issue", "branch-manager", "develop-tiket", "rilis-tiket", "validate-tiket"]


def test_flow_order_and_roles_come_from_the_specs(loaded):
    develop = loaded.catalog.flows["develop-tiket"]
    names = [s.skill for s in develop.steps]
    assert names[:3] == ["gate-validation", "setup-worktree", "map-journey"] and names[-1] == "move-ticket"
    assert len(names) == 28 and "Kerjakan satu atau lebih tiket desain" in develop.sop
    role = {s.skill: s.role for s in develop.steps}
    assert (
        role["wire-states"] == "prototyper" and role["write-microcopy"] == "penulis-ux"
    )  # from the skill's Peran line
    assert (
        role["sync-mockup"] == "qa"
        and role["critique-concepts"] == "reviewer"
        and role["build-mockup"] == "desainer-visual"
    )
    assert role["gate-validation"] == "spv" and role["open-pr"] == "release"  # shared steps: lead, or step_roles
    assert loaded.catalog.skills["open-pr"].shared and "Draft PR" in loaded.catalog.skills["open-pr"].instructions


def test_ticket_size_decides_which_steps_run(loaded):
    develop, validate = loaded.catalog.flows["develop-tiket"], loaded.catalog.flows["validate-tiket"]
    small = [s.skill for s in develop.steps_for(TicketSize.KECIL)]
    assert "explore-concepts" not in small and "write-flow" not in small and "wire-states" in small
    assert len(develop.steps_for(TicketSize.BESAR)) == 28
    assert [s.skill for s in validate.steps_for(TicketSize.SEDANG) if s.role == "ux-researcher"] == [
        "benchmark-patterns"
    ]


def test_gates_sit_where_the_specs_say_humans_decide(loaded):
    develop = {s.skill: s for s in loaded.catalog.flows["develop-tiket"].steps}
    concept = develop["build-mockup"].gates[0]
    assert (
        concept.kind == "arah-konsep"
        and concept.applies_to(TicketSize.BESAR)
        and not concept.applies_to(TicketSize.SEDANG)
    )
    assert develop["open-pr"].gates[0].kind == "situs-publik"


def test_policy_from_config_matches_the_role_boundaries_in_the_specs(settings):
    policy, problems = load_policy(settings.raw, spec_alias=settings.runtime.spec_alias)
    assert problems == [] and len(policy.roles) == 13

    def effect(role, tool, **arguments):
        return policy.evaluate(role, tool, arguments).effect

    assert effect("prototyper", "write_file", path="prototypes/UX-1/masuk.html") is Effect.ALLOW
    assert effect("prototyper", "write_file", path="tokens/color.json") is Effect.NEEDS_APPROVAL
    assert effect("prototyper", "write_file", path="prototypes/shared/components.css") is Effect.NEEDS_APPROVAL
    assert effect("qa", "write_file", path="prototypes/UX-1/masuk.html") is Effect.DENY  # QA does not fix prototypes
    assert effect("qa", "write_file", path="docs/tickets/UX-1/desain.md") is Effect.ALLOW
    assert effect("reviewer", "write_file", path="docs/tickets/UX-1/x.md") is Effect.DENY
    assert (
        effect("auditor", "write_file", path="docs/x.md") is Effect.DENY
        and effect("auditor", "run_command", command="git log") is Effect.DENY
    )
    assert effect("prototyper", "ticket_update", status="Todo") is Effect.DENY  # only management roles touch tickets
    assert effect("release", "ticket_update", status="Ready To Review") is Effect.ALLOW
    assert effect("release", "ticket_update", status="Done") is Effect.DENY
    assert effect("release", "run_command", command="git push origin main") is Effect.DENY
    assert effect("qa", "run_command", command="node tools/test-states.cjs UX-1 --datar") is Effect.ALLOW
    assert effect("planner", "read_file", path="~/.agent-workflow/uiux/skills/_shared/rules.md") is Effect.ALLOW


def write_specs(root: Path, *, skillset: str | None = None, agent_name: str = "spv") -> None:
    (root / "agents").mkdir(parents=True)
    (root / "skills" / "_shared").mkdir(parents=True)
    (root / "skills" / "develop-tiket").mkdir()
    (root / "skills" / "wire-states").mkdir()
    (root / "agents" / "spv.md").write_text(
        f"---\nname: {agent_name}\ndescription: mandor\n---\nKamu **SPV**.\n", encoding="utf-8"
    )
    (root / "skills" / "develop-tiket" / "SKILL.md").write_text(
        "---\nname: develop-tiket\ndescription: d\n---\nSOP\n", encoding="utf-8"
    )
    (root / "skills" / "wire-states" / "SKILL.md").write_text(
        "---\nname: wire-states\ndescription: d\n---\n**Bidang:** x · **Peran (tim):** SPV · **Dipakai di:** y\n",
        encoding="utf-8",
    )
    table = (
        skillset
        or "| Skill flow | Skill set |\n|---|---|\n| `/develop-tiket` | `open-pr`†, `wire-states` |\n\n## Langkah bersama (†)\n| Langkah | Isi | Rujukan |\n|---|---|---|\n| `open-pr` | Buka PR | flow |\n"
    )
    (root / "skills" / "_shared" / "skillset.md").write_text(table, encoding="utf-8")


def test_minimal_specs_load_and_problems_are_reported_not_raised(tmp_path):
    write_specs(tmp_path)
    good = {"flows": {"develop-tiket": {"lead": "spv"}}}
    result = SpecLoader(tmp_path, good).load()
    assert result.problems == () and [s.skill for s in result.catalog.flows["develop-tiket"].steps] == [
        "open-pr",
        "wire-states",
    ]

    bad = {
        "project": {"situs_publik": "ya"},
        "flows": {
            "develop-tiket": {
                "lead": "spv",
                "step_roles": {"hantu": "spv"},
                "sizes": {"wire-states": ["raksasa"]},
                "gates": [
                    {"before": "tidak-ada", "kind": "k", "reason": "r"},
                    {"before": "open-pr", "kind": "k", "reason": "r", "when": "project.situs_publik"},
                ],
            },
            "flow-liar": {"lead": "spv"},
        },
    }
    problems = "\n".join(SpecLoader(tmp_path, bad).load().problems)
    for expected in (
        "menyebut 'hantu'",
        "ukuran harus dari",
        "butuh before",
        "harus menunjuk nilai boolean",
        "[flows.flow-liar] tidak ada",
    ):
        assert expected in problems
    assert "butuh 'lead'" in "\n".join(SpecLoader(tmp_path, {}).load().problems)
    typo = {"flows": {"develop-tiket": {"lead": "spv", "step_role": {"open-pr": "spv"}}}}
    assert "[flows.develop-tiket] kunci tidak dikenal: step_role" in "\n".join(
        SpecLoader(tmp_path, typo).load().problems
    )


def test_broken_spec_files_are_reported(tmp_path):
    write_specs(
        tmp_path, agent_name="salah", skillset="| x | y |\n|---|---|\n| `/develop-tiket` | `hantu`†, `tidak-ada` |\n"
    )
    problems = "\n".join(SpecLoader(tmp_path, {"flows": {"develop-tiket": {"lead": "spv"}}}).load().problems)
    assert "tidak sama dengan nama berkas" in problems and "'hantu' (†) tidak didefinisikan" in problems
    assert "skill 'tidak-ada' tidak punya SKILL.md" in problems
    assert parse_frontmatter("tanpa frontmatter") == ({}, "tanpa frontmatter")


def test_settings_problems_are_all_reported_at_once(tmp_path):
    path = tmp_path / "agent.toml"
    path.write_text(
        '[runtime]\nmax_steps = 0\nhantu = 1\ndefault_size = "raksasa"\n[model]\nprovider = "lain"\nmodel = ""\n'
        'base_url = "http://contoh.id"\neffort = "super"\nfallbacks = "ya"\ntimeout_seconds = "lama"\n'
        '[ticket_platform]\nkind = "jira"\ndir = "../luar"\n',
        encoding="utf-8",
    )
    with pytest.raises(ConfigError) as error:
        load_settings(path)
    text = "\n".join(error.value.problems)
    for expected in ("runtime.hantu: kunci tidak dikenal", "runtime.max_steps harus lebih dari 0", "default_size harus", "model.provider 'lain' tidak punya adapter",
                     "model.model kosong", "harus https", "tidak ada di network.allowed_hosts", "effort 'super'", "model.fallbacks",
                     "timeout_seconds: tipe nilai salah", "hanya punya adapter 'local'", "harus path relatif"):  # fmt: skip
        assert expected in text
    path.write_text(
        (REPO / "agent.toml").read_text(encoding="utf-8") + "\n[flow.salah-ketik]\nlead = 1\n", encoding="utf-8"
    )
    with pytest.raises(ConfigError, match="\\[flow\\]: bagian tidak dikenal"):
        load_settings(path)
    with pytest.raises(ConfigError, match="tidak ada"):
        load_settings(tmp_path / "tidak-ada.toml")
    path.write_text("ini bukan [toml", encoding="utf-8")
    with pytest.raises(ConfigError, match="TOML tidak sah"):
        load_settings(path)


def test_policy_problems_are_reported():
    config = {"policy": {"ticket_statuses": ["Todo", "Done"], "approval": [{"pattern": "tokens/*"}],
                         "roles": {"x": {"tools": ["terbang"], "commands": ["git status"], "write": ["/etc/*"]}}}}  # fmt: skip
    _, problems = load_policy(config, spec_alias="~/x")
    text = "\n".join(problems)
    for expected in ("butuh pattern dan gate", "alat tidak dikenal: terbang", "tidak punya alat run_command", "tidak punya alat write_file",
                     "harus relatif", "tidak boleh memuat Done"):  # fmt: skip
        assert expected in text
    typo = {"policy": {"default_tool": [], "roles": {"x": {"comands": ["git status"]}}}}
    text = "\n".join(load_policy(typo, spec_alias="~/x")[1])
    assert (
        "[policy] kunci tidak dikenal: default_tool" in text and "[policy.roles.x] kunci tidak dikenal: comands" in text
    )


def test_default_model_settings_follow_the_config(settings):
    assert (
        settings.model.provider == "anthropic"
        and settings.model.model
        and settings.allowed_hosts == {"api.anthropic.com"}
    )
    assert settings.model.input_per_mtok == 4.0 and settings.model.fallbacks == "default"
    assert "ANTHROPIC_API_KEY" in settings.secret_env


def test_swapping_the_provider_is_one_adapter_module_and_one_config_value(monkeypatch):
    """Acceptance: a new provider needs a module named <provider>_model with create(), and nothing else."""
    import sys
    import types
    from dataclasses import replace
    from importlib.machinery import ModuleSpec

    from agent.execution.application.ports import ModelRequest, ModelResponse
    from agent.integration.application.settings import ModelSettings
    from agent.integration.domain.redaction import NetworkAllowlist
    from agent.integration.infrastructure import providers
    from agent.integration.infrastructure.toml_config import check_settings

    class Lain:
        def __init__(self, settings):
            self.model = settings.model

        def complete(self, request: ModelRequest) -> ModelResponse:
            return ModelResponse(text=f"dari {self.model}")

    name = "agent.integration.infrastructure.lain_model"
    module = types.ModuleType(name)
    module.__spec__ = ModuleSpec(name, loader=None)
    module.create = Lain
    monkeypatch.setitem(sys.modules, name, module)

    settings = ModelSettings(provider="lain", model="model-lain", base_url="https://api.lain.contoh")
    model = providers.make_model(settings, NetworkAllowlist(frozenset({"api.lain.contoh"})))
    assert model.complete(ModelRequest("s", (), (), 10)).text == "dari model-lain"
    full = replace(load_settings(REPO / "agent.toml"), model=settings, allowed_hosts=frozenset({"api.lain.contoh"}))
    assert check_settings(full) == []
    with pytest.raises(ConfigError, match="tidak ada di network.allowed_hosts"):
        providers.make_model(settings, NetworkAllowlist(frozenset()))
    assert providers.provider_exists("fake") and providers.provider_exists("anthropic")
    assert not providers.provider_exists("tidak_ada") and not providers.provider_exists("../x")
