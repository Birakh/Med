from unittest.mock import Mock, patch
import pytest
from core.diagnostics import check_connectivity


class FakeResponse:
    status_code = 302
    headers = {"location": "/portal", "content-type": "text/html"}
    def iter_bytes(self):
        yield b"portal"


class FakeStream:
    def __enter__(self): return FakeResponse()
    def __exit__(self, *args): return False


def make_budget(max_bytes=100):
    return Mock(remaining_bytes=lambda: max_bytes, remaining_seconds=lambda: 10.0, record_bytes=Mock(), reserve=Mock())


def test_redirect_is_check_not_authentication():
    budget = make_budget()
    with patch("core.diagnostics.httpx.stream", return_value=FakeStream()):
        result = check_connectivity("http://127.0.0.1:8765/generate_204", 2, budget)
    assert result["status"] == "CHECK"
    assert result["http_status"] == 302
    assert result["redirect"] == "/portal"


def test_invalid_scheme_rejected():
    with pytest.raises(ValueError):
        check_connectivity("ftp://example.com", 2, make_budget())


def test_body_over_remaining_budget_rejected():
    budget = make_budget(max_bytes=2)
    with patch("core.diagnostics.httpx.stream", return_value=FakeStream()):
        with pytest.raises(RuntimeError, match="remaining byte budget"):
            check_connectivity("http://127.0.0.1/", 2, budget)
