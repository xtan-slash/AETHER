"""Deterministic, non-executing natural-language motion proposals."""

import re
from dataclasses import dataclass

from aether.models import MotionCommand
from aether.validation import validate_command


@dataclass(frozen=True)
class RobotIntent:
    """A parsed motion proposal. It never sends commands to a robot."""

    action: str
    command: MotionCommand
    explanation: str


@dataclass(frozen=True)
class IntentResult:
    """Result of parsing and validating a natural-language instruction."""

    accepted: bool
    intent: RobotIntent | None
    message: str


_SPEEDS = {
    "slowly": 0.08,
    "slow": 0.08,
    "carefully": 0.08,
    "normally": 0.15,
    "normal": 0.15,
    "at normal speed": 0.15,
    "quickly": 0.25,
    "fast": 0.25,
}

_PATTERNS = (
    (re.compile(r"(?:move|go) forward(?: (slowly|slow|carefully|normally|normal|quickly|fast|at normal speed))?"), "forward"),
    (re.compile(r"(?:move|go) backward(?: (slowly|slow|carefully|normally|normal|quickly|fast|at normal speed))?"), "backward"),
    (re.compile(r"(?:turn|rotate) left(?: (slowly|slow|carefully|normally|normal|quickly|fast|at normal speed))?"), "left"),
    (re.compile(r"(?:turn|rotate) right(?: (slowly|slow|carefully|normally|normal|quickly|fast|at normal speed))?"), "right"),
)


def parse_instruction(
    instruction: str,
    *,
    max_linear: float = 0.5,
    max_angular: float = 1.0,
) -> IntentResult:
    """Parse a small explicit command grammar into a validated proposal.

    Parsing is deterministic and has no hardware or simulator side effects.
    Unsupported or ambiguous instructions are rejected without motion.
    """

    if not isinstance(instruction, str) or not instruction.strip():
        return IntentResult(False, None, "Enter a non-empty instruction.")

    text = " ".join(instruction.lower().strip().split()).rstrip(".")
    if text in {"stop", "halt", "emergency stop"}:
        intent = RobotIntent(
            "stop",
            MotionCommand(emergency_stop=True),
            "Request an immediate software stop.",
        )
        return IntentResult(True, intent, "Stop proposal accepted.")

    for pattern, action in _PATTERNS:
        match = pattern.fullmatch(text)
        if match:
            speed_word = match.group(1)
            speed = _SPEEDS.get(speed_word, 0.15)
            if action == "forward":
                command = MotionCommand(linear=speed)
                explanation = f"Propose moving forward at {speed:.2f} m/s."
            elif action == "backward":
                command = MotionCommand(linear=-speed)
                explanation = f"Propose moving backward at {speed:.2f} m/s."
            elif action == "left":
                command = MotionCommand(angular=speed * 2.0)
                explanation = f"Propose rotating left at {speed * 2.0:.2f} rad/s."
            else:
                command = MotionCommand(angular=-speed * 2.0)
                explanation = f"Propose rotating right at {speed * 2.0:.2f} rad/s."

            validation = validate_command(
                command,
                max_linear=max_linear,
                max_angular=max_angular,
            )
            if not validation.valid:
                return IntentResult(False, None, validation.message)
            intent = RobotIntent(action, command, explanation)
            return IntentResult(True, intent, "Instruction parsed and validated.")

    return IntentResult(
        False,
        None,
        "Instruction not understood. Use a simple forward, backward, left, right, or stop command.",
    )
