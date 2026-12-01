def evaluate_detection(observations=None):
    observations = observations or {}

    reviewed = observations.get("reviewed", False)
    alert_count = observations.get("alert_count")
    log_count = observations.get("log_count")

    if not reviewed or alert_count is None:
        status = "INCONCLUSIVE"
    elif alert_count > 0:
        status = "DETECTION OBSERVED"
    else:
        status = "NO ALERT OBSERVED"

    return {
        "status": status,
        "alert_count": alert_count,
        "log_count": log_count,
        "monitoring_reviewed": reviewed,
        "detection_probability": "NOT CALCULATED",
    }
