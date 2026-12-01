"""Model providers by name. Adding a provider = one adapter module and one entry here; nothing else changes."""

from __future__ import annotations

from collections.abc import Callable
from urllib.parse import urlsplit

from agent.execution.application.ports import ModelPort
from agent.integration.application.settings import ConfigError, ModelSettings
from agent.integration.domain.redaction import NetworkAllowlist
from agent.integration.infrastructure.scripted_model import ScriptedModel


def _anthropic(settings: ModelSettings) -> ModelPort:
    from agent.integration.infrastructure.anthropic_model import AnthropicModelAdapter

    return AnthropicModelAdapter(settings)


def _fake(_: ModelSettings) -> ModelPort:
    return ScriptedModel.always_done()  # every step ends with a finished handoff: walks a flow without a model


PROVIDERS: dict[str, Callable[[ModelSettings], ModelPort]] = {"anthropic": _anthropic, "fake": _fake}


def make_model(settings: ModelSettings, network: NetworkAllowlist) -> ModelPort:
    factory = PROVIDERS.get(settings.provider)
    if factory is None:
        raise ConfigError([f"model.provider '{settings.provider}' tidak punya adapter (ada: {', '.join(PROVIDERS)})"])
    host = urlsplit(settings.base_url).hostname or ""
    if settings.provider != "fake" and not network.allows(host):
        raise ConfigError([f"host model '{host}' tidak ada di network.allowed_hosts"])
    return factory(settings)
