from aether.models import MotionCommand
from aether.safety import apply_obstacle_guard


def test_blocks_forward_motion_when_left_sensor_is_close():
    command, blocked, message = apply_obstacle_guard(
        MotionCommand(linear=0.2), 0.15, 0.8
    )
    assert blocked
    assert command == MotionCommand()
    assert "Obstacle detected" in message


def test_blocks_forward_motion_when_right_sensor_is_close():
    command, blocked, _ = apply_obstacle_guard(
        MotionCommand(linear=0.2), 0.8, 0.2
    )
    assert blocked
    assert command.linear == 0.0


def test_allows_forward_motion_when_path_is_clear():
    requested = MotionCommand(linear=0.2, angular=0.1)
    command, blocked, message = apply_obstacle_guard(requested, 0.5, 0.6)
    assert not blocked
    assert command == requested
    assert message == "Path clear."


def test_missing_sensor_reading_fails_safe():
    command, blocked, _ = apply_obstacle_guard(
        MotionCommand(linear=0.2), None, 0.5
    )
    assert blocked
    assert command == MotionCommand()


def test_reverse_motion_is_not_blocked_by_front_guard():
    requested = MotionCommand(linear=-0.2)
    command, blocked, _ = apply_obstacle_guard(requested, 0.05, 0.05)
    assert not blocked
    assert command == requested


def test_turning_in_place_is_not_blocked_by_front_guard():
    requested = MotionCommand(angular=0.5)
    command, blocked, _ = apply_obstacle_guard(requested, 0.05, 0.05)
    assert not blocked
    assert command == requested
