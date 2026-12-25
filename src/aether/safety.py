"""Simulator-independent obstacle response for differential-drive robots."""

import math

from aether.models import MotionCommand


def apply_obstacle_guard(
    command: MotionCommand,
    left_distance_m: float | None,
    right_distance_m: float | None,
    stop_distance_m: float = 0.25,
) -> tuple[MotionCommand, bool, str]:
    """Stop forward motion when either front sensor detects a nearby obstacle.

    Missing or non-finite readings fail safe for forward motion. Reverse and
    in-place turning commands are not blocked by this front-facing guard.
    """
    if command.linear <= 0:
        return command, False, "No forward motion requested."

    readings = (left_distance_m, right_distance_m)
    if any(value is None or not math.isfinite(value) or value < 0 for value in readings):
        return MotionCommand(), True, "Front sensor reading unavailable; forward motion blocked."

    if not math.isfinite(stop_distance_m) or stop_distance_m < 0:
        return MotionCommand(), True, "Invalid stop distance; forward motion blocked."

    nearest = min(readings)
    if nearest <= stop_distance_m:
        return MotionCommand(), True, f"Obstacle detected at {nearest:.3f} m; forward motion blocked."

    return command, False, "Path clear."


def choose_avoidance_command(
    left_distance_m: float | None,
    right_distance_m: float | None,
    *,
    forward_speed_mps: float = 0.15,
    turn_speed_radps: float = 0.7,
    stop_distance_m: float = 0.25,
) -> tuple[MotionCommand, str]:
    """Choose a simple reactive command from two forward-facing range sensors.

    Positive angular velocity means turn left; negative means turn right.
    When both sensors are blocked, the robot stops instead of guessing.
    """
    values = (left_distance_m, right_distance_m)
    if any(value is None or not math.isfinite(value) or value < 0 for value in values):
        return MotionCommand(), "Sensor data unavailable: stopping."

    if (
        not math.isfinite(stop_distance_m)
        or stop_distance_m < 0
        or not math.isfinite(forward_speed_mps)
        or forward_speed_mps < 0
        or not math.isfinite(turn_speed_radps)
        or turn_speed_radps < 0
    ):
        return MotionCommand(), "Invalid avoidance configuration: stopping."

    left_blocked = left_distance_m <= stop_distance_m
    right_blocked = right_distance_m <= stop_distance_m

    if left_blocked and right_blocked:
        return MotionCommand(), "Both sides blocked: stopping."
    if left_blocked:
        return MotionCommand(angular=-turn_speed_radps), "Obstacle left: turning right."
    if right_blocked:
        return MotionCommand(angular=turn_speed_radps), "Obstacle right: turning left."

    return MotionCommand(linear=forward_speed_mps), "Path clear: moving forward."
