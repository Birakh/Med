class TrafficBudget:
    def __init__(self, limits):
        self.limits = limits
        self.http_requests = 0
        self.dns_queries = 0
        self.new_connections = 0
        self.bytes_transferred = 0

    def reserve(self, http=0, dns=0, connections=0):
        proposed = {
            "http_requests": self.http_requests + http,
            "dns_queries": self.dns_queries + dns,
            "new_connections": self.new_connections + connections,
        }

        checks = {
            "http_requests": "max_http_requests",
            "dns_queries": "max_dns_queries",
            "new_connections": "max_new_connections",
        }

        for metric, limit_key in checks.items():
            if proposed[metric] > self.limits[limit_key]:
                raise RuntimeError(f"Budget exceeded: {metric}")

        self.http_requests = proposed["http_requests"]
        self.dns_queries = proposed["dns_queries"]
        self.new_connections = proposed["new_connections"]

    def record_bytes(self, amount):
        if amount < 0:
            raise ValueError("Invalid byte count")

        proposed = self.bytes_transferred + amount

        if proposed > self.limits["max_bytes"]:
            raise RuntimeError("Byte budget exceeded")

        self.bytes_transferred = proposed

    def summary(self):
        return {
            "http_requests": self.http_requests,
            "dns_queries": self.dns_queries,
            "new_connections": self.new_connections,
            "bytes_transferred": self.bytes_transferred,
            "limits": self.limits,
        }
