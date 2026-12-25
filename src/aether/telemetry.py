"""Simple JSON Lines telemetry recorder."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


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
            file.write(json.dumps(entry, ensure_ascii=False) + "\n")
