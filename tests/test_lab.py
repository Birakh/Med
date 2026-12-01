import pytest
from lab.mock_portal import start_lab


def test_lab_rejects_non_loopback_host():
    with pytest.raises(ValueError, match="loopback"):
        start_lab("0.0.0.0", 8765)
