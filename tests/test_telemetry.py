import json

from aether.telemetry import TelemetryRecorder


def test_records_timestamped_json_line(tmp_path):
    path = tmp_path / "logs" / "events.jsonl"
    recorder = TelemetryRecorder(path)
    recorder.record({"type": "test", "value": 42})

    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert "timestamp" in entry
    assert entry["event"] == {"type": "test", "value": 42}
