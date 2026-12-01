"""Shared kernel: the few types every bounded context agrees on. Keep it minimal."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Protocol

_TICKET_RX = re.compile(r"^[A-Za-z][A-Za-z0-9]*-[0-9]+$")
_RUN_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


class DomainError(Exception):
    """An invariant or a rule of the domain was violated."""


@dataclass(frozen=True)
class TicketId:
    """KODE of a ticket, e.g. UX-12."""

    value: str

    def __post_init__(self) -> None:
        if not _TICKET_RX.match(self.value):
            raise DomainError(f"KODE tiket tidak sah: {self.value!r} (bentuk: HURUF-ANGKA, mis. UX-12)")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class RunId:
    value: str

    def __post_init__(self) -> None:
        if not _RUN_RX.match(self.value):
            raise DomainError(f"id run tidak sah: {self.value!r}")

    def __str__(self) -> str:
        return self.value


class Clock(Protocol):
    """Port for time. The domain never reads the clock itself; callers pass timestamps in."""

    def now(self) -> str:
        """Current time as an ISO-8601 string."""
        ...

    def monotonic_ms(self) -> int:
        """Monotonic milliseconds, for durations."""
        ...
