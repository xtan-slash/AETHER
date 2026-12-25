"""JSON Lines telemetry recording and offline command replay helpers."""

import json
import math
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from aether.models import MotionCommand


class TelemetryRecorder:
    """Append timestamped events to a JSONL file."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, event: dict[str, Any]) -> None:
        """Write one event with an ISO-8601 UTC timestamp."""
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
        }
        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry, ensure_ascii=False, allow_nan=False) + "\n")


def iter_events(path: str | Path) -> Iterator[dict[str, Any]]:
    """Yield validated timestamped events from a JSONL recording."""
    recording = Path(path)
    with recording.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                timestamp = entry["timestamp"]
                event = entry["event"]
                datetime.fromisoformat(timestamp)
                if not isinstance(event, dict):
                    raise TypeError("event must be a JSON object")
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                raise ValueError(
                    f"Invalid telemetry entry at line {line_number}: {exc}"
                ) from exc
            yield entry


def iter_recorded_commands(
    path: str | Path,
) -> Iterator[tuple[datetime, MotionCommand]]:
    """Yield validated timestamped motion commands without executing them."""
    for entry in iter_events(path):
        event = entry["event"]
        if event.get("type") != "motion_command":
            continue
        command_data = event.get("command")
        if not isinstance(command_data, dict):
            raise TypeError("motion_command event is missing its command object")
        try:
            linear = float(command_data["linear_mps"])
            angular = float(command_data["angular_radps"])
            emergency_stop = command_data.get("emergency_stop", False)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Invalid recorded motion command") from exc
        if not math.isfinite(linear) or not math.isfinite(angular):
            raise ValueError("Recorded motion command contains a non-finite value")
        if not isinstance(emergency_stop, bool):
            raise TypeError("Recorded emergency_stop value must be a boolean")
        command = MotionCommand(
            linear=linear,
            angular=angular,
            emergency_stop=emergency_stop,
        )
        yield datetime.fromisoformat(entry["timestamp"]), command


def summarize_recording(
    path: str | Path,
    obstacle_distance_m: float = 0.25,
) -> dict[str, Any]:
    """Calculate descriptive metrics from a recording; never actuates hardware."""
    if not math.isfinite(obstacle_distance_m) or obstacle_distance_m < 0:
        raise ValueError("obstacle_distance_m must be finite and non-negative")

    events = list(iter_events(path))
    if not events:
        return {
            "duration_s": 0.0,
            "motion_command_count": 0,
            "navigation_decision_count": 0,
            "obstacle_encounters": 0,
            "estimated_distance_m": 0.0,
            "navigation_states": {},
        }

    parsed = [
        (datetime.fromisoformat(entry["timestamp"]), entry["event"])
        for entry in events
    ]
    duration_s = max(0.0, (parsed[-1][0] - parsed[0][0]).total_seconds())
    command_count = 0
    decision_count = 0
    obstacle_encounters = 0
    navigation_states: dict[str, int] = {}
    estimated_distance_m = 0.0
    previous_command: tuple[datetime, float] | None = None

    for timestamp, event in parsed:
        event_type = event.get("type")
        if event_type == "navigation_decision":
            decision_count += 1
            state = event.get("state")
            if isinstance(state, str):
                navigation_states[state] = navigation_states.get(state, 0) + 1
            sensors = event.get("sensors")
            if isinstance(sensors, dict):
                readings = (sensors.get("left_m"), sensors.get("right_m"))
                if any(
                    isinstance(value, (int, float))
                    and math.isfinite(value)
                    and 0 <= value <= obstacle_distance_m
                    for value in readings
                ):
                    obstacle_encounters += 1
        elif event_type == "motion_command":
            command_count += 1
            command_data = event.get("command")
            if not isinstance(command_data, dict):
                raise ValueError("motion_command event is missing its command object")
            try:
                linear = float(command_data["linear_mps"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("Invalid recorded motion command") from exc
            if not math.isfinite(linear):
                raise ValueError("Recorded motion command contains a non-finite value")
            if previous_command is not None:
                previous_time, previous_linear = previous_command
                elapsed = max(0.0, (timestamp - previous_time).total_seconds())
                estimated_distance_m += abs(previous_linear) * elapsed
            previous_command = (timestamp, linear)

    if previous_command is not None:
        previous_time, previous_linear = previous_command
        elapsed = max(0.0, (parsed[-1][0] - previous_time).total_seconds())
        estimated_distance_m += abs(previous_linear) * elapsed

    return {
        "duration_s": round(duration_s, 3),
        "motion_command_count": command_count,
        "navigation_decision_count": decision_count,
        "obstacle_encounters": obstacle_encounters,
        "estimated_distance_m": round(estimated_distance_m, 3),
        "navigation_states": navigation_states,
    }
