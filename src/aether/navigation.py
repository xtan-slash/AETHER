"""Timed, simulator-independent navigation state machine."""

import math
from dataclasses import dataclass
from enum import Enum

from aether.models import MotionCommand


class NavigationState(str, Enum):
    """High-level state of the reactive navigation controller."""

    IDLE = "idle"
    FORWARD = "forward"
    TURNING = "turning"
    BLOCKED = "blocked"


@dataclass(frozen=True)
class NavigationDecision:
    """State and motion output produced by one navigation update."""

    state: NavigationState
    command: MotionCommand
    message: str


class NavigationController:
    """Navigate using two front range sensors and a timed turning manoeuvre.

    This is a local reactive controller, not a global path planner. A turn is
    held for a configured duration, after which sensor readings are checked
    again before forward motion is resumed.
    """

    def __init__(
        self,
        *,
        forward_speed_mps: float = 0.15,
        turn_speed_radps: float = 0.7,
        stop_distance_m: float = 0.25,
        turn_duration_s: float = 0.8,
    ) -> None:
        self.forward_speed_mps = forward_speed_mps
        self.turn_speed_radps = turn_speed_radps
        self.stop_distance_m = stop_distance_m
        self.turn_duration_s = turn_duration_s
        self.state = NavigationState.IDLE
        self._turn_elapsed_s = 0.0
        self._turn_command = MotionCommand()

    def reset(self) -> None:
        """Return the controller to its safe idle state."""
        self.state = NavigationState.IDLE
        self._turn_elapsed_s = 0.0
        self._turn_command = MotionCommand()

    def update(
        self,
        left_distance_m: float | None,
        right_distance_m: float | None,
        dt_s: float,
        *,
        enabled: bool = True,
    ) -> NavigationDecision:
        """Advance navigation by one time step and return the requested motion."""
        if not enabled:
            self.reset()
            return NavigationDecision(self.state, MotionCommand(), "Navigation disabled.")

        config = (
            self.forward_speed_mps,
            self.turn_speed_radps,
            self.stop_distance_m,
            self.turn_duration_s,
        )
        if (
            any(not math.isfinite(value) for value in config)
            or self.forward_speed_mps < 0
            or self.turn_speed_radps <= 0
            or self.stop_distance_m < 0
            or self.turn_duration_s <= 0
            or not math.isfinite(dt_s)
            or dt_s < 0
        ):
            self.state = NavigationState.BLOCKED
            return NavigationDecision(
                self.state, MotionCommand(), "Invalid navigation input or configuration: stopping."
            )

        readings = (left_distance_m, right_distance_m)
        if any(
            value is None or not math.isfinite(value) or value < 0
            for value in readings
        ):
            self.state = NavigationState.BLOCKED
            return NavigationDecision(
                self.state, MotionCommand(), "Sensor data unavailable: stopping."
            )

        if self.state == NavigationState.TURNING:
            self._turn_elapsed_s += dt_s
            if self._turn_elapsed_s < self.turn_duration_s:
                return NavigationDecision(
                    self.state, self._turn_command, "Executing timed avoidance turn."
                )
            self.state = NavigationState.FORWARD
            self._turn_elapsed_s = 0.0
            self._turn_command = MotionCommand()
            return NavigationDecision(
                self.state, MotionCommand(), "Turn interval complete; checking path."
            )

        left_blocked = left_distance_m <= self.stop_distance_m
        right_blocked = right_distance_m <= self.stop_distance_m

        if left_blocked and right_blocked:
            self.state = NavigationState.BLOCKED
            return NavigationDecision(
                self.state, MotionCommand(), "Both sides blocked: waiting safely."
            )

        if left_blocked or right_blocked:
            self.state = NavigationState.TURNING
            self._turn_elapsed_s = 0.0
            self._turn_command = MotionCommand(
                angular=(
                    -self.turn_speed_radps if left_blocked else self.turn_speed_radps
                )
            )
            direction = "right" if left_blocked else "left"
            return NavigationDecision(
                self.state, self._turn_command, f"Obstacle detected: turning {direction}."
            )

        self.state = NavigationState.FORWARD
        return NavigationDecision(
            self.state,
            MotionCommand(linear=self.forward_speed_mps),
            "Path clear: moving forward.",
        )
