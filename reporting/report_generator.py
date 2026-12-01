import json
import os
from datetime import datetime, timezone
from pathlib import Path


def generate_reports(results, config, base_dir=None):
    base = Path(base_dir) if base_dir else Path.cwd()
    report_dir = Path(config["reporting"]["directory"])
    if not report_dir.is_absolute():
        report_dir = base / report_dir
    report_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(report_dir, 0o700)
    except OSError:
        pass
    payload = dict(results)
    payload.setdefault("generated_at", datetime.now(timezone.utc).isoformat())
    technical_file = report_dir / "latest.json"
    technical_file.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    try:
        os.chmod(technical_file, 0o600)
    except OSError:
        pass

    management_file = None
    if config.get("assessment", {}).get("management_report", False):
        management_dir = Path(config["reporting"]["management_directory"])
        if not management_dir.is_absolute():
            management_dir = base / management_dir
        management_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        try:
            os.chmod(management_dir, 0o700)
        except OSError:
            pass
        management = {
            "application": payload.get("application"),
            "generated_at": payload["generated_at"],
            "assessment": payload.get("assessment"),
            "summary": {
                "connectivity": payload.get("connectivity", {}).get("status"),
                "dns": payload.get("dns", {}).get("status"),
                "tls": payload.get("tls", {}).get("status"),
                "detection": payload.get("detection", {}).get("status"),
            },
            "traffic": payload.get("traffic"),
            "limitations": [
                "Detection probability was not calculated.",
                "Monitoring conclusions require security-team evidence.",
                "Connectivity results apply only to tested endpoints.",
                "HTTP response status alone does not establish authentication success.",
            ],
        }
        management_file = management_dir / "management_latest.json"
        management_file.write_text(json.dumps(management, indent=2, sort_keys=True), encoding="utf-8")
        try:
            os.chmod(management_file, 0o600)
        except OSError:
            pass
    return technical_file, management_file
