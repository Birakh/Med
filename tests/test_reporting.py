import json
from reporting.report_generator import generate_reports


def test_report_generation(tmp_path):
    config = {"reporting": {"directory": "reports", "management_directory": "reports/management"}, "assessment": {"management_report": True}}
    results = {"application": {"name": "MEDALLIONNET"}, "assessment": {}, "connectivity": {"status": "CHECK"}, "dns": {"status": "OK"}, "tls": {"status": "VERIFIED"}, "detection": {"status": "INCONCLUSIVE"}, "traffic": {}}
    technical, management = generate_reports(results, config, base_dir=tmp_path)
    assert json.loads(technical.read_text())["connectivity"]["status"] == "CHECK"
    assert management.exists()
