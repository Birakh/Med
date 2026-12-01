def estimate_noise(profile, limits):
    requests = profile["planned_http_requests"]
    dns = profile["planned_dns_queries"]
    connections = profile["planned_connections"]

    within_budget = (
        requests <= limits["max_http_requests"]
        and dns <= limits["max_dns_queries"]
        and connections <= limits["max_new_connections"]
    )

    total = requests + dns + connections

    if not within_budget:
        level = "OVER BUDGET"
    elif total <= 5:
        level = "LOW"
    elif total <= 15:
        level = "MODERATE"
    else:
        level = "HIGH"

    return {
        "estimated_noise": level,
        "planned_http_requests": requests,
        "planned_dns_queries": dns,
        "planned_connections": connections,
        "within_budget": within_budget,
        "monitoring_visibility": "POSSIBLE",
        "detection_probability": "UNKNOWN",
        "note": "Traffic volume is not a measure of detectability.",
    }
