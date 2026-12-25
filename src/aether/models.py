"""Core data models shared by AETHER modules."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MotionCommand:
    """A differential-drive motion request in SI units."""

    linear: float = 0.0
    angular: float = 0.0
    emergency_stop: bool = False


@dataclass(frozen=True)
class ValidationResult:
    """Outcome of validating a proposed command."""

    valid: bool
    message: str
