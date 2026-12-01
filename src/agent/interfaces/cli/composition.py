"""Composition root: the one place where ports meet their adapters."""

from __future__ import annotations

import os
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from pathlib import Path

from agent.execution.application.agent_loop import LoopDeps
from agent.execution.application.ports import LoopSettings, ModelPort
from agent.execution.application.service import ExecutionService
from agent.execution.infrastructure.file_run_repository import FileRunRepository
from agent.execution.infrastructure.system_clock import SystemClock
from agent.execution.infrastructure.tools import ToolRegistry, command_tool, file_tools
from agent.execution.infrastructure.workspace import Workspace
from agent.governance.application.gates import ApproveGate, RejectGate
from agent.governance.infrastructure.execution_adapters import ExecutionGateLedger, GovernancePolicy
from agent.governance.infrastructure.policy_loader import load_policy
from agent.integration.application.settings import ConfigError, Settings
from agent.integration.domain.redaction import NetworkAllowlist, Redactor
from agent.integration.infrastructure.local_platforms import LocalDocsPlatform, LocalTicketPlatform
from agent.integration.infrastructure.providers import PROVIDERS, make_model
from agent.integration.infrastructure.toml_config import check_settings, load_settings
from agent.shared.kernel import Clock, RunId
from agent.workflow.application.ports import Catalog, OrchestrationSettings
from agent.workflow.application.run_ticket import RunTicket
from agent.workflow.application.use_cases import ResumeRun, RunEpic, ValidateConfig
from agent.workflow.infrastructure.execution_dispatcher import ExecutionDispatcher, SequentialRunIds, handoff_contract
from agent.workflow.infrastructure.file_epic_repository import FileEpicRepository
from agent.workflow.infrastructure.spec_loader import SpecLoader
from agent.workflow.infrastructure.ticket_tools import ticket_tools


@dataclass
class App:
    settings: Settings
    workspace: Workspace
    catalog: Catalog
    execution: ExecutionService
    dispatcher: ExecutionDispatcher
    epics: FileEpicRepository
    tickets: LocalTicketPlatform
    run_ticket: RunTicket
    run_epic: RunEpic
    resume_run: ResumeRun
    approve_gate: ApproveGate
    reject_gate: RejectGate
    tools: ToolRegistry
    tools_for: Callable[[str], Iterable[str]]
    redactor: Redactor


def find_config(explicit: str | None) -> Path:
    """--config, then $AGENT_CONFIG, then agent.toml next to the installed specs (the repository root)."""
    if explicit or os.environ.get("AGENT_CONFIG"):
        return Path(explicit or os.environ["AGENT_CONFIG"]).resolve()
    here = Path.cwd() / "agent.toml"
    return here if here.is_file() else Path(__file__).resolve().parents[4] / "agent.toml"


def validate(config_path: Path, provider: str | None = None) -> tuple[Settings | None, Catalog | None, list[str]]:
    """Load everything and collect every problem. Never raises for a bad config or bad specs."""
    try:
        settings = _settings(config_path, provider)
    except ConfigError as error:
        return None, None, error.problems
    _, policy_problems = load_policy(settings.raw, spec_alias=settings.runtime.spec_alias)

    def policy_covers_roles(catalog: Catalog) -> list[str]:
        declared = set(settings.raw.get("policy", {}).get("roles", {}))
        used = {step.role for flow in catalog.flows.values() for step in flow.steps}
        missing = [
            f"agent.toml: peran '{r}' dipakai flow tetapi tidak punya [policy.roles.{r}]"
            for r in sorted(used - declared)
        ]
        extra = [
            f"agent.toml: [policy.roles.{r}] bukan peran di spesifikasi" for r in sorted(declared - set(catalog.roles))
        ]
        return missing + extra

    catalog, problems = ValidateConfig(SpecLoader(config_path.parent, settings.raw), [policy_covers_roles]).execute()
    return settings, catalog, policy_problems + problems


def build(
    config_path: Path,
    workspace_dir: Path,
    *,
    provider: str | None = None,
    model: ModelPort | None = None,
    clock: Clock | None = None,
) -> App:
    settings, catalog, problems = validate(config_path, provider)
    if problems or settings is None or catalog is None:
        raise ConfigError(problems)
    runtime = settings.runtime
    workspace = Workspace(workspace_dir.resolve(), config_path.parent.resolve(), runtime.spec_alias)
    if not workspace.root.is_dir():
        raise ConfigError([f"workspace tidak ada: {workspace.root}"])
    secrets = tuple(os.environ.get(name, "") for name in (*settings.secret_env, settings.model.api_key_env) if name)
    redactor = Redactor(secrets)
    state = workspace.root / runtime.state_dir
    clock = clock or SystemClock()

    policy, _ = load_policy(settings.raw, spec_alias=runtime.spec_alias)
    tickets = LocalTicketPlatform(workspace.root / settings.ticket_platform.dir)
    tools = ToolRegistry(
        [
            *file_tools(workspace),
            command_tool(workspace, timeout_seconds=runtime.command_timeout_seconds),
            *ticket_tools(tickets, policy.ticket_statuses),
        ],
        output_limit=runtime.tool_output_limit,
        redact=redactor.redact,
    )
    deps = LoopDeps(
        model=model or make_model(settings.model, NetworkAllowlist(settings.allowed_hosts)),
        tools=tools,
        policy=GovernancePolicy(policy),
        runs=FileRunRepository(state / "runs", redact=redactor.redact),
        clock=clock,
        check_output=handoff_contract,
        settings=LoopSettings(
            max_output_tokens=settings.model.max_output_tokens,
            context_limit_tokens=runtime.context_limit_tokens,
            compact_keep_steps=runtime.compact_keep_steps,
            max_policy_denials=runtime.max_policy_denials,
        ),
    )
    execution = ExecutionService(deps)
    dispatcher = ExecutionDispatcher(
        execution, policy.tools_for, max_steps=runtime.max_steps, token_budget=runtime.token_budget
    )
    epics = FileEpicRepository(state / "epics")
    run_ticket = RunTicket(
        catalog,
        epics,
        tickets,
        LocalDocsPlatform(workspace.root / settings.docs_platform.dir),
        dispatcher,
        SequentialRunIds(clock, lambda run_id: deps.runs.exists(RunId(run_id))),
        OrchestrationSettings(runtime.default_size, runtime.retry_limit, runtime.spec_alias),
    )
    ledger = ExecutionGateLedger(execution)
    return App(
        settings=settings,
        workspace=workspace,
        catalog=catalog,
        execution=execution,
        dispatcher=dispatcher,
        epics=epics,
        tickets=tickets,
        run_ticket=run_ticket,
        run_epic=RunEpic(run_ticket),
        resume_run=ResumeRun(run_ticket, epics, dispatcher),
        approve_gate=ApproveGate(ledger, clock),
        reject_gate=RejectGate(ledger, clock),
        tools=tools,
        tools_for=policy.tools_for,
        redactor=redactor,
    )


def _settings(config_path: Path, provider: str | None) -> Settings:
    settings = load_settings(config_path)
    if provider is None:
        return settings
    if provider not in PROVIDERS:
        raise ConfigError([f"--provider '{provider}' tidak dikenal (ada: {', '.join(PROVIDERS)})"])
    settings = replace(settings, model=replace(settings.model, provider=provider))
    problems = check_settings(settings)
    if problems:
        raise ConfigError(problems)
    return settings
