import pytest
from core.traffic_budget import TrafficBudget

LIMITS = {"max_http_requests": 1, "max_dns_queries": 1, "max_new_connections": 1, "max_bytes": 4, "max_duration_seconds": 10}


def test_reserve_and_record_bytes():
    budget = TrafficBudget(LIMITS)
    budget.reserve(http=1, dns=1, connections=1)
    budget.record_bytes(4)
    assert budget.summary()["bytes_transferred"] == 4


def test_request_limit_is_enforced_without_incrementing():
    budget = TrafficBudget(LIMITS)
    budget.reserve(http=1)
    with pytest.raises(RuntimeError, match="http_requests"):
        budget.reserve(http=1)
    assert budget.http_requests == 1


def test_byte_limit_is_enforced():
    budget = TrafficBudget(LIMITS)
    with pytest.raises(RuntimeError, match="Byte budget"):
        budget.record_bytes(5)


def test_invalid_limits_rejected():
    with pytest.raises(ValueError):
        TrafficBudget({"max_http_requests": -1})
