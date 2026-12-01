import pytest
from main import load_config, _safe_endpoint, _validate_endpoint


def test_project_config_loads():
    config = load_config()
    assert config["application"]["version"] == "2.2.1"
    assert "low" in config["traffic_limits"]


def test_url_metadata_redacts_query_and_fragment():
    assert _safe_endpoint("https://example.test/check?token=secret#frag") == "https://example.test/check"


def test_endpoint_rejects_embedded_credentials():
    with pytest.raises(ValueError, match="Credentials"):
        _validate_endpoint("https://user:pass@example.test/check", "example.test")
