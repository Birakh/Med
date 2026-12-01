from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from behavior.user_profiles import get_profile
from monitoring.noise_estimator import estimate_noise

console = Console()


def run_preflight(profile_name, budget_name, config):
    profile = get_profile(profile_name)
    limits = config["traffic_limits"][budget_name]

    estimate = estimate_noise(profile, limits)

    console.print(
        Panel(
            "[bold cyan]MEDALLIONNET 2.2[/bold cyan]\n"
            "ACTIVITY & TRAFFIC ASSESSMENT",
            border_style="cyan",
        )
    )

    table = Table(title="Pre-flight assessment")
    table.add_column("Metric")
    table.add_column("Value")

    table.add_row("Profile", profile["name"])
    table.add_row("Budget", budget_name.upper())
    table.add_row("Estimated traffic", estimate["estimated_noise"])
    table.add_row(
        "HTTP requests",
        str(estimate["planned_http_requests"]),
    )
    table.add_row(
        "DNS queries",
        str(estimate["planned_dns_queries"]),
    )
    table.add_row(
        "New connections",
        str(estimate["planned_connections"]),
    )
    table.add_row("Monitoring visibility", "POSSIBLE")
    table.add_row("Detection probability", "UNKNOWN")
    table.add_row(
        "Budget",
        "WITHIN LIMIT" if estimate["within_budget"]
        else "EXCEEDED",
    )

    console.print(table)

    console.print(
        Panel(
            "[yellow]WARNING:[/yellow] Activity may be logged "
            "or monitored. Low traffic does not imply "
            "undetectability.",
            border_style="yellow",
        )
    )

    for activity in profile["activity"]:
        console.print(f"  - {activity}")

    if not estimate["within_budget"]:
        return False, estimate

    if config["assessment"]["require_confirmation"]:
        answer = console.input(
            "\nProceed with authorized diagnostics? [y/N]: "
        ).strip().lower()

        if answer != "y":
            return False, estimate

    return True, estimate
