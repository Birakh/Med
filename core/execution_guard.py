from __future__ import annotations

import threading
import time


class ExecutionGuard:
    """Cooperative emergency-stop and elapsed-time guard."""

    def __init__(self, max_duration_seconds: int):
        if max_duration_seconds <= 0:
            raise ValueError("max_duration_seconds must be positive")
        self.max_duration_seconds = max_duration_seconds
        self.started = time.monotonic()
        self._stop = threading.Event()

    def stop(self) -> None:
        self._stop.set()

    def remaining_seconds(self) -> float:
        return max(0.0, self.max_duration_seconds - (time.monotonic() - self.started))

    def check(self) -> None:
        if self._stop.is_set():
            raise RuntimeError("Emergency stop activated")
        elapsed = time.monotonic() - self.started
        if elapsed > self.max_duration_seconds:
            self.stop()
            raise RuntimeError("Maximum execution duration exceeded")
