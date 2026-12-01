from __future__ import annotations

import argparse
import logging
import signal
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from behavior.user_profiles import get_profile
from core.diagnostics import run_diagnostics
from core.execution_guard import ExecutionGuard
from core.json_logging import configure_json_logging
from core.traffic_budget import TrafficBudget
from lab.mock_portal import start_lab
from monitoring.detection_metrics import evaluate_detection
from monitoring.preflight_warning import run_preflight
from reporting.report_generator import generate_reports
from reporting.evidence_store import store_assessment
from security.tls_audit import inspect_tls

console = Console()
LOGGER = logging.getLogger("medallionnet")
ACTIVE_GUARD = None
PROJECT_DIR = Path(__file__).resolve().parent


def load_config(path: str | Path | None = None) -> dict:
    config_path = Path(path) if path else PROJECT_DIR / "config.yaml"
    try:
        with config_path.open("r", encoding="utf-8") as handle:
            config = yaml.safe_load(handle)
    except (OSError, yaml.YAMLError) as exc:
        raise ValueError(f"Unable to load configuration {config_path}: {exc}") from exc
    if not isinstance(config, dict):
        raise ValueError("Configuration root must be a YAML mapping")
    required = ("application", "diagnostics", "assessment", "traffic_limits", "reporting")
    missing = [key for key in required if key not in config]
    if missing:
        raise ValueError(f"Missing configuration sections: {', '.join(missing)}")
    if config["assessment"].get("traffic_budget") not in config["traffic_limits"]:
        raise ValueError("assessment.traffic_budget must name a configured traffic limit")
    if config["assessment"].get("require_confirmation") is not True:
        raise ValueError("assessment.require_confirmation must remain true; use --confirm for explicit non-interactive approval")
    timeout = config["diagnostics"].get("timeout")
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("diagnostics.timeout must be a positive number")
    return config


def _safe_endpoint(url: str) -> str:
    parsed = urlsplit(url)
    # Query strings and fragments can carry tokens; do not persist or display them.
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))


def _validate_endpoint(url: str, tls_host: str) -> None:
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Connectivity URL must be an absolute HTTP or HTTPS URL")
    if parsed.username or parsed.password:
        raise ValueError("Credentials must not be embedded in diagnostic URLs")
    if not tls_host or any(char in tls_host for char in "/\\@"):
        raise ValueError("TLS host must be a hostname, not a URL or credential string")


def diagnose(config: dict, url: str, tls_host: str, timeout: float,
             profile_name: str, budget_name: str, confirmed: bool = False) -> int:
    _validate_endpoint(url, tls_host)
    assessment = config["assessment"]
    limits = config["traffic_limits"].get(budget_name)
    if limits is None:
        raise ValueError(f"Unknown traffic budget: {budget_name}")
    profile = get_profile(profile_name)

    safe_url = _safe_endpoint(url)
    if assessment.get("require_preflight", True):
        proceed, estimate = run_preflight(
            profile_name, budget_name, config, confirmed=confirmed,
            endpoints={"connectivity_url": safe_url, "tls_host": tls_host},
        )
        if not proceed:
            console.print("[yellow]Assessment cancelled before network activity.[/yellow]")
            return 2
    else:
        estimate = None
        if not confirmed:
            if console.input("Confirm these endpoints are in your authorized scope? [y/N]: ").strip().lower() != "y":
                return 2

    global ACTIVE_GUARD
    guard = ExecutionGuard(limits["max_duration_seconds"])
    ACTIVE_GUARD = guard
    budget = TrafficBudget(limits, guard=guard)
    console.print(Panel(
        f"[bold cyan]{config['application']['name']} {config['application']['version']}[/bold cyan]\n"
        "Low-impact, bounded network diagnostics",
        border_style="cyan",
    ))

    LOGGER.info("diagnostics_started", extra={"profile": profile_name, "budget": budget_name})
    results = run_diagnostics(url, tls_host, timeout, budget)
    results["tls"] = inspect_tls(tls_host, timeout=min(timeout, 8), budget=budget, guard=guard)
    results["application"] = config["application"]
    results["assessment"] = {
        "mode": "network_diagnostics",
        "profile": profile_name,
        "profile_name": profile["name"],
        "traffic_budget": budget_name,
        "authorized_scope_confirmation": True,
        "endpoints": {"connectivity_url": safe_url, "tls_host": tls_host},
        "preflight": estimate,
    }
    results["detection"] = evaluate_detection()
    results["traffic"] = budget.summary()

    table = Table(title="Diagnostic Results")
    table.add_column("Component", style="cyan")
    table.add_column("Result")
    table.add_row("Platform", results["platform"])
    table.add_row("Local IP", results["local_ip"])
    table.add_row("Gateway", results["gateway"])
    table.add_row("DNS", results["dns"]["status"])
    table.add_row("Connectivity", results["connectivity"]["status"])
    table.add_row("TLS", results["tls"]["status"])
    table.add_row("Traffic budget", budget_name.upper())
    console.print(table)

    technical, management = generate_reports(results, config, base_dir=PROJECT_DIR)
    evidence_database = store_assessment(results, config, base_dir=PROJECT_DIR)
    LOGGER.info("diagnostics_completed", extra={"technical_report": str(technical), "management_report": str(management) if management else None, "evidence_database": str(evidence_database)})
    console.print(f"\n[green]Technical report: {technical}[/green]")
    if management:
        console.print(f"[green]Management report: {management}[/green]")
    console.print(f"[green]SQLite evidence: {evidence_database}[/green]")
    ACTIVE_GUARD = None
    return 0


def build_parser(config: dict) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MEDALLIONNET network diagnostics and controlled lab")
    parser.add_argument("--config", default=str(PROJECT_DIR / "config.yaml"), help="Path to YAML configuration")
    commands = parser.add_subparsers(dest="command", required=True)
    diagnostic = commands.add_parser("diagnose", help="Run bounded network diagnostics")
    diagnostic.add_argument("--url", default=config["diagnostics"]["connectivity_url"])
    diagnostic.add_argument("--tls-host", default=config["diagnostics"]["tls_host"])
    diagnostic.add_argument("--timeout", type=float, default=config["diagnostics"]["timeout"])
    diagnostic.add_argument("--profile", choices=("basic", "intermediate", "advanced"), default=config["assessment"]["default_profile"])
    diagnostic.add_argument("--budget", choices=tuple(config["traffic_limits"]), default=config["assessment"]["traffic_budget"])
    diagnostic.add_argument("--confirm", action="store_true", help="Explicitly confirm authorization for the configured endpoints")
    lab = commands.add_parser("lab", help="Start the loopback-only mock captive portal")
    lab.add_argument("--host", default=config.get("lab", {}).get("host", "127.0.0.1"))
    lab.add_argument("--port", type=int, default=config.get("lab", {}).get("port", 8765))
    return parser


def _handle_stop_signal(signum, frame):
    if ACTIVE_GUARD is not None:
        ACTIVE_GUARD.stop()
        LOGGER.warning("emergency_stop_signal", extra={"signal": signum})
    else:
        raise KeyboardInterrupt


def main(argv: list[str] | None = None) -> int:
    try:
        # Load the default config first so CLI defaults are available.
        preliminary = argparse.ArgumentParser(add_help=False)
        preliminary.add_argument("--config", default=str(PROJECT_DIR / "config.yaml"))
        known, _ = preliminary.parse_known_args(argv)
        config = load_config(known.config)
        configure_json_logging(config["reporting"].get("event_log", "reports/events.jsonl"), base_dir=PROJECT_DIR)
        signal.signal(signal.SIGTERM, _handle_stop_signal)
        parser = build_parser(config)
        args = parser.parse_args(argv)
        if args.command == "diagnose":
            return diagnose(config, args.url, args.tls_host, args.timeout, args.profile, args.budget, args.confirm)
        if args.command == "lab":
            start_lab(args.host, args.port)
            return 0
    except KeyboardInterrupt:
        console.print("\n[yellow]Emergency stop requested. No further actions will be started.[/yellow]")
        LOGGER.warning("emergency_stop_keyboard_interrupt")
        return 130
    except (ValueError, RuntimeError) as exc:
        console.print(f"[red]Error: {exc}[/red]")
        LOGGER.exception("execution_failed")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
