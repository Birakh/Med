
import argparse
import json
from pathlib import Path

import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from core.diagnostics import run_diagnostics
from security.tls_audit import inspect_tls
from lab.mock_portal import start_lab


console = Console()


def load_config():
    with open("config.yaml", encoding="utf-8") as file:
        return yaml.safe_load(file)


def diagnose(url, tls_host, timeout):
    console.print(
        Panel(
            "[bold cyan]MEDALLIONNET 2.0[/bold cyan]\n"
            "Network Security Diagnostics",
            border_style="cyan"
        )
    )

    results = run_diagnostics(url, timeout)
    results["tls"] = inspect_tls(tls_host)

    table = Table(title="Diagnostic Results")

    table.add_column("Component", style="cyan")
    table.add_column("Result")

    table.add_row("Platform", results["platform"])
    table.add_row("Local IP", results["local_ip"])
    table.add_row("Gateway", results["gateway"])
    table.add_row("DNS", results["dns"]["status"])
    table.add_row(
        "Connectivity",
        results["connectivity"]["status"]
    )
    table.add_row("TLS", results["tls"]["status"])

    console.print(table)

    Path("reports").mkdir(exist_ok=True)

    with open(
        "reports/latest.json",
        "w",
        encoding="utf-8"
    ) as report:
        json.dump(results, report, indent=4)

    console.print(
        "\n[green]Report saved: reports/latest.json[/green]"
    )


def main():
    config = load_config()

    parser = argparse.ArgumentParser(
        description="MEDALLIONNET 2.0"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    diagnostic = subparsers.add_parser("diagnose")

    diagnostic.add_argument(
        "--url",
        default=config["diagnostics"]["connectivity_url"]
    )

    diagnostic.add_argument(
        "--tls-host",
        default=config["diagnostics"]["tls_host"]
    )

    diagnostic.add_argument(
        "--timeout",
        type=float,
        default=config["diagnostics"]["timeout"]
    )

    subparsers.add_parser("lab")

    args = parser.parse_args()

    if args.command == "diagnose":
        diagnose(
            args.url,
            args.tls_host,
            args.timeout
        )

    elif args.command == "lab":
        start_lab()


if __name__ == "__main__":
    main()
