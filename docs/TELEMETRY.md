# AETHER experiment telemetry

## Where recordings are stored

The Webots controller writes one JSON Lines (`.jsonl`) file per simulation run to:

- Windows: `%USERPROFILE%\AETHER\recordings`
- Linux: `~/AETHER/recordings`

The filename includes a UTC timestamp. Recordings are kept outside the repository so experiment data does not accidentally become source-code commits.

## Event format

Each line is a separate JSON object with:
- `timestamp`: ISO-8601 UTC timestamp.
- `event`: an event object.

The Webots controller records experiment start/end events, navigation state changes, and motion-command changes. Navigation events include the front sensor distances and the state/message selected by the controller. Motion commands use SI units: metres per second and radians per second.

## Inspect a recording with Python

```python
from pathlib import Path

from aether.telemetry import iter_events

recording = Path.home() / "AETHER" / "recordings" / "your_run.jsonl"

for entry in iter_events(recording):
    print(entry["timestamp"], entry["event"])
```

## Extract the recorded command sequence

```python
from pathlib import Path

from aether.telemetry import iter_recorded_commands

recording = Path.home() / "AETHER" / "recordings" / "your_run.jsonl"

for timestamp, command in iter_recorded_commands(recording):
    print(timestamp, command)
```

The command iterator reconstructs timestamped `MotionCommand` values for offline inspection and analysis. It does **not** send commands to Webots or physical hardware. Actuator replay is intentionally not implemented yet; it needs a separate supervised playback adapter with speed limits, an explicit enable step, and a stop mechanism.

## Data safety

Treat recordings as experimental data. Review them before sharing because future sensors or integrations may add environment-specific information. Never use a recorded command sequence to drive physical hardware without revalidation, supervision, and an independent emergency stop.

## Generate an experiment summary

After installing AETHER, run:

```bash
aether summary --log path/to/recording.jsonl
```

The summary reports:
- Recording duration.
- Number of recorded motion commands.
- Number of navigation decisions and counts by navigation state.
- Obstacle encounters where a recorded front sensor reading is at or below the configured threshold.
- Estimated distance from recorded linear commands and event timestamps.

Distance is an estimate: the recorder stores command changes rather than continuous wheel odometry. It is not a substitute for encoder-based distance measurement. The analytics command only reads a file and never sends commands to a robot.
