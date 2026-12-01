import json
import sqlite3
import os
import stat
from reporting.evidence_store import store_assessment


def test_assessment_is_persisted_in_sqlite(tmp_path):
    config = {"reporting": {"evidence_database": "reports/evidence.sqlite3"}}
    results = {
        "application": {"name": "MEDALLIONNET", "version": "2.2.1"},
        "assessment": {"mode": "network_diagnostics", "profile": "basic", "traffic_budget": "low"},
        "connectivity": {"status": "CHECK"},
    }
    database = store_assessment(results, config, base_dir=tmp_path)
    with sqlite3.connect(database) as connection:
        row = connection.execute("SELECT mode, profile, result_json FROM assessments").fetchone()
    assert row[0] == "network_diagnostics"
    assert row[1] == "basic"
    assert json.loads(row[2])["connectivity"]["status"] == "CHECK"
    if os.name == "posix":
        assert stat.S_IMODE(database.stat().st_mode) == 0o600
