PROFILES = {
    "basic": {
        "name": "Basic Guest",
        "description": "Ordinary permitted guest workflow",
        "planned_http_requests": 1,
        "planned_dns_queries": 1,
        "planned_connections": 2,
        "activity": [
            "Connectivity check",
            "DNS resolution",
            "TLS inspection",
        ],
    },
    "intermediate": {
        "name": "Intermediate User",
        "description": "Limited technical diagnostics",
        "planned_http_requests": 3,
        "planned_dns_queries": 2,
        "planned_connections": 3,
        "activity": [
            "Connectivity diagnostics",
            "DNS inspection",
            "HTTP response inspection",
        ],
    },
    "advanced": {
        "name": "Security Assessor",
        "description": "Approved security assessment",
        "planned_http_requests": 8,
        "planned_dns_queries": 4,
        "planned_connections": 8,
        "activity": [
            "Approved connectivity testing",
            "Authentication policy review",
            "Session policy review",
            "TLS inspection",
        ],
    },
}


def get_profile(profile_name):
    if profile_name not in PROFILES:
        raise ValueError(f"Unknown profile: {profile_name}")

    return PROFILES[profile_name]
