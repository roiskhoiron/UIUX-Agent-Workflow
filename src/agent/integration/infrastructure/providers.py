"""Model providers by name. A provider is one adapter module: `<provider>_model.py` in this package with a
`create(settings) -> ModelPort` function. Swapping providers = that one module plus `model.provider` in agent.toml."""

from __future__ import annotations

import importlib
import importlib.util
import re
from typing import cast
from urllib.parse import urlsplit

from agent.execution.application.ports import ModelPort
from agent.integration.application.settings import ConfigError, ModelSettings
from agent.integration.domain.redaction import NetworkAllowlist
from agent.integration.infrastructure.scripted_model import ScriptedModel

FAKE = "fake"  # built in: every step ends with a finished handoff, so a flow can be walked without a model
_NAME = re.compile(r"^[a-z][a-z0-9_]*$")


def _module(provider: str) -> str:
    return f"{__package__}.{provider}_model"


def provider_exists(provider: str) -> bool:
    if provider == FAKE:
        return True
    return bool(_NAME.match(provider)) and importlib.util.find_spec(_module(provider)) is not None


def make_model(settings: ModelSettings, network: NetworkAllowlist) -> ModelPort:
    if settings.provider == FAKE:
        return ScriptedModel.always_done()
    if not provider_exists(settings.provider):
        raise ConfigError([f"model.provider '{settings.provider}' tidak punya adapter ({settings.provider}_model.py)"])
    host = urlsplit(settings.base_url).hostname or ""
    if not network.allows(host):
        raise ConfigError([f"host model '{host}' tidak ada di network.allowed_hosts"])
    return cast(ModelPort, importlib.import_module(_module(settings.provider)).create(settings))
