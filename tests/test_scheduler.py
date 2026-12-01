from behavior.activity_scheduler import ActivityScheduler


def test_scheduler_records_local_lab_events_without_waiting():
    scheduler = ActivityScheduler(actions=[{"action": "test", "think_time": 0}])
    events = scheduler.run(lambda action: "ok", wait=False)
    assert events[0]["status"] == "COMPLETED"
    assert events[0]["environment"] == "LOCAL_LAB"


def test_scheduler_stops_after_failure():
    scheduler = ActivityScheduler(actions=[{"action": "one", "think_time": 0}, {"action": "two", "think_time": 0}])
    events = scheduler.run(lambda action: (_ for _ in ()).throw(RuntimeError()) if action == "one" else "ok", wait=False)
    assert len(events) == 1
    assert events[0]["status"] == "FAILED"
