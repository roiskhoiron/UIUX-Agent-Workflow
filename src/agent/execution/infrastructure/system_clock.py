"""Clock backed by the operating system."""

from __future__ import annotations

import time
from datetime import UTC, datetime


class SystemClock:
    def now(self) -> str:
        return datetime.now(UTC).isoformat(timespec="seconds")

    def monotonic_ms(self) -> int:
        return int(time.monotonic() * 1000)
