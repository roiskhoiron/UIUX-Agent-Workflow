"""Runtime settings as plain data. Loaded from agent.toml by the infrastructure; no SDK types here."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any


class ConfigError(Exception):
    """agent.toml or the specs cannot be used as they are. Carries every problem found."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems


@dataclass(frozen=True)
class ModelSettings:
    provider: str = "anthropic"
    model: str = ""
    api_key_env: str = "ANTHROPIC_API_KEY"
    base_url: str = "https://api.anthropic.com"
    timeout_seconds: float = 300.0
    max_retries: int = 3
    max_output_tokens: int = 16000
    effort: str = ""  # empty = the model's default
    fallbacks: str = ""  # "default" enables server-side refusal fallbacks
    prompt_caching: bool = True
    input_per_mtok: float | None = None  # prices for the cost estimate; None = no estimate
    output_per_mtok: float | None = None


@dataclass(frozen=True)
class RuntimeSettings:
    state_dir: str = ".agent"
    max_steps: int = 30
    token_budget: int = 400_000
    context_limit_tokens: int = 150_000
    compact_keep_steps: int = 4
    max_policy_denials: int = 3
    retry_limit: int = 1
    default_size: str = "sedang"
    tool_output_limit: int = 12_000
    command_timeout_seconds: int = 120
    spec_alias: str = "~/.agent-workflow/uiux"


@dataclass(frozen=True)
class PlatformSettings:
    kind: str = "local"
    dir: str = ""


@dataclass(frozen=True)
class Settings:
    runtime: RuntimeSettings = RuntimeSettings()
    model: ModelSettings = ModelSettings()
    allowed_hosts: frozenset[str] = frozenset()
    secret_env: tuple[str, ...] = ()
    ticket_platform: PlatformSettings = PlatformSettings(dir="tickets")
    docs_platform: PlatformSettings = PlatformSettings(dir="docs/tickets")
    raw: Mapping[str, Any] = field(default_factory=dict)  # the whole file, for the sections other contexts read
