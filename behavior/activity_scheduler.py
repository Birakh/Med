import time
from datetime import datetime, timezone


BASIC_LAB_JOURNEY = [
    {"action": "open_lab_portal", "think_time": 2},
    {"action": "read_lab_page", "think_time": 5},
    {"action": "open_lab_status", "think_time": 2},
]


class ActivityScheduler:
    def __init__(self, actions=None):
        self.actions = actions or BASIC_LAB_JOURNEY
        self.events = []

    def run(self, handler, wait=True):
        for item in self.actions:
            action = item["action"]
            think_time = item["think_time"]

            event = {
                "action": action,
                "started_at": datetime.now(
                    timezone.utc
                ).isoformat(),
                "think_time_seconds": think_time,
                "environment": "LOCAL_LAB",
            }

            try:
                result = handler(action)
                event["status"] = "COMPLETED"
                event["result"] = str(result)
            except Exception as error:
                event["status"] = "FAILED"
                event["error"] = str(error)

            self.events.append(event)

            if wait and think_time:
                time.sleep(think_time)

            if event["status"] == "FAILED":
                break

        return self.events
