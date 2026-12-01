"""SQLite-backed local evidence persistence using only the Python standard library."""

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def store_assessment(results: dict, config: dict, base_dir=None) -> Path:
    base = Path(base_dir) if base_dir else Path.cwd()
    configured = config["reporting"].get("evidence_database", "reports/evidence.sqlite3")
    database = Path(configured)
    if not database.is_absolute():
        database = base / database
    database.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(database.parent, 0o700)
    except OSError:
        pass

    payload = json.dumps(results, ensure_ascii=False, sort_keys=True)
    created_at = datetime.now(timezone.utc).isoformat()
    application = results.get("application", {})
    assessment = results.get("assessment", {})

    with sqlite3.connect(database, timeout=5.0) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute(
            """CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                application_name TEXT NOT NULL,
                application_version TEXT NOT NULL,
                mode TEXT NOT NULL,
                profile TEXT,
                traffic_budget TEXT,
                result_json TEXT NOT NULL
            )"""
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_assessments_created_at ON assessments(created_at)"
        )
        connection.execute(
            """INSERT INTO assessments (
                created_at, application_name, application_version, mode,
                profile, traffic_budget, result_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                created_at,
                str(application.get("name", "MEDALLIONNET")),
                str(application.get("version", "unknown")),
                str(assessment.get("mode", "unknown")),
                assessment.get("profile"),
                assessment.get("traffic_budget"),
                payload,
            ),
        )
    try:
        os.chmod(database, 0o600)
    except OSError:
        pass
    return database
