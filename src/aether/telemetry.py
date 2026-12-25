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
            raise ValueError("Recorded emergency_stop value must be a boolean")
        command = MotionCommand(
            linear=linear,
            angular=angular,
            emergency_stop=emergency_stop,
        )
        yield datetime.fromisoformat(entry["timestamp"]), command
