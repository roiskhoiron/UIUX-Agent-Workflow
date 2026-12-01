"""Integration domain: keep secrets out of anything that is logged or shown."""

from __future__ import annotations

from dataclasses import dataclass

MASK = "[DISAMARKAN]"


@dataclass(frozen=True)
class Redactor:
    secrets: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        # longest first, so that a secret containing another one is masked whole
        ordered = tuple(sorted({s for s in self.secrets if len(s) >= 6}, key=len, reverse=True))
        object.__setattr__(self, "secrets", ordered)

    def redact(self, text: str) -> str:
        for secret in self.secrets:
            text = text.replace(secret, MASK)
        return text


@dataclass(frozen=True)
class NetworkAllowlist:
    hosts: frozenset[str]

    def allows(self, host: str) -> bool:
        return host.strip().lower() in self.hosts
