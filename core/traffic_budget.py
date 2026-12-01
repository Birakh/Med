from __future__ import annotations

import threading


class TrafficBudget:
    REQUIRED_LIMITS = (
        "max_http_requests", "max_dns_queries", "max_new_connections",
        "max_bytes", "max_duration_seconds",
    )

    def __init__(self, limits: dict, guard=None):
        missing = [key for key in self.REQUIRED_LIMITS if key not in limits]
        if missing:
            raise ValueError(f"Missing traffic limits: {', '.join(missing)}")
        if any(not isinstance(limits[key], int) or limits[key] < 0 for key in self.REQUIRED_LIMITS):
            raise ValueError("Traffic limits must be non-negative integers")
        if limits["max_duration_seconds"] == 0:
            raise ValueError("max_duration_seconds must be greater than zero")
        self.limits = dict(limits)
        self.guard = guard
        self.http_requests = self.dns_queries = self.new_connections = self.bytes_transferred = 0
        self._lock = threading.Lock()

    def _check(self):
        if self.guard:
            self.guard.check()

    def reserve(self, http=0, dns=0, connections=0):
        self._check()
        values = {"http_requests": http, "dns_queries": dns, "new_connections": connections}
        if any(not isinstance(value, int) or value < 0 for value in values.values()):
            raise ValueError("Reservation values must be non-negative integers")
        keys = {"http_requests": "max_http_requests", "dns_queries": "max_dns_queries", "new_connections": "max_new_connections"}
        with self._lock:
            proposed = {name: getattr(self, name) + amount for name, amount in values.items()}
            for metric, value in proposed.items():
                if value > self.limits[keys[metric]]:
                    raise RuntimeError(f"Budget exceeded: {metric}")
            for metric, value in proposed.items():
                setattr(self, metric, value)

    def record_bytes(self, amount):
        self._check()
        if not isinstance(amount, int) or amount < 0:
            raise ValueError("Invalid byte count")
        with self._lock:
            proposed = self.bytes_transferred + amount
            if proposed > self.limits["max_bytes"]:
                raise RuntimeError("Byte budget exceeded")
            self.bytes_transferred = proposed

    def remaining_bytes(self):
        return max(0, self.limits["max_bytes"] - self.bytes_transferred)

    def remaining_seconds(self):
        if self.guard:
            return self.guard.remaining_seconds()
        return float(self.limits["max_duration_seconds"])

    def summary(self):
        with self._lock:
            return {
                "http_requests": self.http_requests,
                "dns_queries": self.dns_queries,
                "new_connections": self.new_connections,
                "bytes_transferred": self.bytes_transferred,
                "limits": dict(self.limits),
            }
