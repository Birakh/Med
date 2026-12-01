import json
from pathlib import Path


def generate_reports(results, config):
    report_dir = Path(config["reporting"]["directory"])
    report_dir.mkdir(parents=True, exist_ok=True)

    technical_file = report_dir / "latest.json"

    technical_file.write_text(
        json.dumps(results, indent=4),
        encoding="utf-8",
    )

    management_dir = Path(
        config["reporting"]["management_directory"]
    )

    if config["assessment"]["management_report"]:
        management_dir.mkdir(parents=True, exist_ok=True)

        management = {
            "application": results["application"],
            "assessment": results["assessment"],
            "summary": {
                "connectivity": results["connectivity"]["status"],
                "dns": results["dns"]["status"],
                "tls": results["tls"]["status"],
                "detection": results["detection"]["status"],
            },
            "traffic": results["traffic"],
            "limitations": [
                "Detection probability was not calculated.",
                "Monitoring conclusions require security-team evidence.",
                "Connectivity results apply only to tested endpoints.",
            ],
        }

        management_file = (
            management_dir / "management_latest.json"
        )

        management_file.write_text(
            json.dumps(management, indent=4),
            encoding="utf-8",
        )

        return technical_file, management_file

    return technical_file, None
