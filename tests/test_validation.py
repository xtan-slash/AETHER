import math

from aether.models import MotionCommand
from aether.validation import validate_command


def test_accepts_command_within_limits():
    result = validate_command(MotionCommand(linear=0.2, angular=0.5))
    assert result.valid


def test_rejects_linear_speed_over_limit():
    result = validate_command(MotionCommand(linear=0.8))
    assert not result.valid
    assert "Linear" in result.message


def test_rejects_non_finite_values():
    result = validate_command(MotionCommand(linear=math.inf))
    assert not result.valid


def test_stop_request_is_accepted():
    result = validate_command(MotionCommand(emergency_stop=True))
    assert result.valid


def test_rejects_negative_configured_limit():
    result = validate_command(MotionCommand(), max_linear=-1)
    assert not result.valid
