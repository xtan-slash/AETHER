"""Tests for deterministic natural-language intent parsing."""

import pytest

from aether.command_parser import parse_instruction
from aether.models import MotionCommand


@pytest.mark.parametrize(
    ("instruction", "expected"),
    [
        ("move forward slowly", MotionCommand(linear=0.08)),
        ("GO FORWARD", MotionCommand(linear=0.15)),
        ("move backward fast", MotionCommand(linear=-0.25)),
        ("turn left", MotionCommand(angular=0.3)),
        ("rotate right carefully", MotionCommand(angular=-0.16)),
    ],
)
def test_parses_supported_motion(instruction, expected):
    result = parse_instruction(instruction)
    assert result.accepted
    assert result.intent.command == expected
    assert result.intent.explanation


@pytest.mark.parametrize("instruction", ["stop", "halt", "emergency stop"])
def test_parses_stop_without_motion(instruction):
    result = parse_instruction(instruction)
    assert result.accepted
    assert result.intent.action == "stop"
    assert result.intent.command.emergency_stop


@pytest.mark.parametrize(
    "instruction",
    [
        "",
        "move somewhere",
        "move forward and then turn left",
        "move forward when an obstacle appears",
        "go forward at maximum speed",
    ],
)
def test_rejects_ambiguous_or_unsupported_instructions(instruction):
    result = parse_instruction(instruction)
    assert not result.accepted
    assert result.intent is None


def test_rejects_motion_outside_configured_limits():
    result = parse_instruction("turn left fast", max_angular=0.4)
    assert not result.accepted
    assert result.intent is None


def test_parser_does_not_execute_or_mutate_input():
    instruction = "move forward slowly"
    result = parse_instruction(instruction)
    assert result.accepted
    assert instruction == "move forward slowly"
