import pytest
from core.execution_guard import ExecutionGuard


def test_emergency_stop_is_checked():
    guard = ExecutionGuard(30)
    guard.stop()
    with pytest.raises(RuntimeError, match="Emergency stop"):
        guard.check()


def test_remaining_seconds_is_bounded():
    guard = ExecutionGuard(30)
    assert 0 < guard.remaining_seconds() <= 30
