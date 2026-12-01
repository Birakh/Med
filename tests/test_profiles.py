import pytest
from behavior.user_profiles import get_profile


def test_basic_profile_has_expected_plan():
    profile = get_profile("basic")
    assert profile["planned_http_requests"] == 1
    assert profile["planned_dns_queries"] == 1


def test_unknown_profile_rejected():
    with pytest.raises(ValueError):
        get_profile("unknown")


def test_profile_is_defensive_copy():
    first = get_profile("basic")
    first["activity"].append("mutated")
    assert "mutated" not in get_profile("basic")["activity"]
