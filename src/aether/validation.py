"""Validation for simulator-independent motion commands."""

import math

from aether.models import MotionCommand, ValidationResult


def validate_command(
    command: MotionCommand,
    max_linear: float = 0.5,
    max_angular: float = 1.0,
) -> ValidationResult:
    """Validate finite command values and configured speed limits."""

    if not math.isfinite(max_linear) or not math.isfinite(max_angular):
        return ValidationResult(False, "Configured limits must be finite numbers.")
    if max_linear < 0 or max_angular < 0:
        return ValidationResult(False, "Configured limits cannot be negative.")
    if not math.isfinite(command.linear) or not math.isfinite(command.angular):
        return ValidationResult(False, "Motion values must be finite numbers.")
    if command.emergency_stop:
        return ValidationResult(True, "Stop request accepted by software validator.")
    if abs(command.linear) > max_linear:
        return ValidationResult(False, f"Linear speed exceeds limit ({max_linear} m/s).")
    if abs(command.angular) > max_angular:
        return ValidationResult(False, f"Angular speed exceeds limit ({max_angular} rad/s).")
    return ValidationResult(True, "Command is within configured limits.")
