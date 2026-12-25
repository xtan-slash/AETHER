import math

from aether.models import MotionCommand
from aether.navigation import NavigationController, NavigationState


def test_starts_idle_and_moves_forward_when_path_is_clear():
    navigator = NavigationController()
    decision = navigator.update(0.6, 0.7, 0.1)
    assert decision.state == NavigationState.FORWARD
    assert decision.command == MotionCommand(linear=0.15)


def test_starts_timed_right_turn_when_left_sensor_is_blocked():
    navigator = NavigationController()
    decision = navigator.update(0.1, 0.6, 0.1)
    assert decision.state == NavigationState.TURNING
    assert decision.command == MotionCommand(angular=-0.7)


def test_timed_turn_continues_until_duration_then_pauses_to_recheck():
    navigator = NavigationController(turn_duration_s=0.5)
    navigator.update(0.1, 0.6, 0.1)
    during_turn = navigator.update(0.1, 0.6, 0.2)
    assert during_turn.state == NavigationState.TURNING
    assert during_turn.command == MotionCommand(angular=-0.7)

    completed = navigator.update(0.1, 0.6, 0.3)
    assert completed.state == NavigationState.FORWARD
    assert completed.command == MotionCommand()


def test_turns_left_when_right_sensor_is_blocked():
    navigator = NavigationController()
    decision = navigator.update(0.6, 0.1, 0.1)
    assert decision.command == MotionCommand(angular=0.7)


def test_stops_when_both_sides_are_blocked():
    navigator = NavigationController()
    decision = navigator.update(0.1, 0.1, 0.1)
    assert decision.state == NavigationState.BLOCKED
    assert decision.command == MotionCommand()


def test_missing_or_non_finite_sensor_data_fails_safe():
    navigator = NavigationController()
    assert navigator.update(None, 0.5, 0.1).command == MotionCommand()
    assert navigator.update(math.nan, 0.5, 0.1).state == NavigationState.BLOCKED


def test_invalid_time_step_fails_safe():
    navigator = NavigationController()
    decision = navigator.update(0.5, 0.5, -0.1)
    assert decision.state == NavigationState.BLOCKED
    assert decision.command == MotionCommand()


def test_disabling_navigation_resets_to_idle():
    navigator = NavigationController()
    navigator.update(0.1, 0.6, 0.1)
    decision = navigator.update(0.5, 0.5, 0.1, enabled=False)
    assert decision.state == NavigationState.IDLE
    assert decision.command == MotionCommand()
