"""Simulator-independent obstacle guard for forward motion requests."""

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
