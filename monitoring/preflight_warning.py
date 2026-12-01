from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from behavior.user_profiles import get_profile
from monitoring.noise_estimator import estimate_noise

console = Console()


def run_preflight(profile_name, budget_name, config, confirmed=False, endpoints=None):
    profile = get_profile(profile_name)
    limits = config["traffic_limits"][budget_name]
    estimate = estimate_noise(profile, limits)
    console.print(Panel(
        f"[bold cyan]{config['application']['name']} {config['application']['version']}[/bold cyan]\nACTIVITY & TRAFFIC ASSESSMENT",
        border_style="cyan",
    ))
    table = Table(title="Pre-flight assessment")
    table.add_column("Metric")
    table.add_column("Value")
    table.add_row("Profile", profile["name"])
    table.add_row("Budget", budget_name.upper())
    table.add_row("Estimated traffic", estimate["estimated_noise"])
    table.add_row("HTTP requests", str(estimate["planned_http_requests"]))
    table.add_row("DNS queries", str(estimate["planned_dns_queries"]))
    table.add_row("New connections", str(estimate["planned_connections"]))
    table.add_row("Monitoring visibility", "POSSIBLE")
    table.add_row("Detection probability", "UNKNOWN")
    table.add_row("Budget", "WITHIN LIMIT" if estimate["within_budget"] else "EXCEEDED")
    if endpoints:
        table.add_row("Connectivity endpoint", endpoints.get("connectivity_url", ""))
        table.add_row("TLS hostname", endpoints.get("tls_host", ""))
    console.print(table)
    console.print(Panel(
        "[yellow]WARNING:[/yellow] Activity may be logged or monitored. "
        "Low traffic does not imply undetectability. Proceed only against systems in your explicitly authorized scope.",
        border_style="yellow",
    ))
    for activity in profile["activity"]:
        console.print(f"  - {activity}")
    if not estimate["within_budget"]:
        return False, estimate
    if not confirmed:
        answer = console.input("\nI confirm these endpoints are within my authorized scope. Proceed? [y/N]: ").strip().lower()
        if answer != "y":
            return False, estimate
    return True, estimate
