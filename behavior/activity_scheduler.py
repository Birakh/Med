from datetime import datetime, timezone

BASIC_LAB_JOURNEY = [
    {"action": "open_lab_portal", "think_time": 2},
    {"action": "read_lab_page", "think_time": 5},
    {"action": "open_lab_status", "think_time": 2},
]


class ActivityScheduler:
    """Sequential lab-only scheduler; it does not emulate human behavior on real networks."""
    def __init__(self, actions=None, guard=None):
        self.actions = list(actions) if actions is not None else list(BASIC_LAB_JOURNEY)
        self.events = []
        self.guard = guard

    def run(self, handler, wait=False):
        import time
        for item in self.actions:
            if self.guard:
                self.guard.check()
            action = item["action"]
            think_time = item.get("think_time", 0)
            if not isinstance(think_time, (int, float)) or think_time < 0:
                raise ValueError("think_time must be non-negative")
            event = {
                "action": action,
                "started_at": datetime.now(timezone.utc).isoformat(),
                "think_time_seconds": think_time,
                "environment": "LOCAL_LAB",
            }
            try:
                event["result"] = str(handler(action))
                event["status"] = "COMPLETED"
            except Exception as error:
                event["status"] = "FAILED"
                event["error"] = type(error).__name__
            self.events.append(event)
            if event["status"] == "FAILED":
                break
            if wait and think_time:
                time.sleep(think_time)
        return self.events
