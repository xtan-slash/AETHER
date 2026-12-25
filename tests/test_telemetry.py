import json

import pytest

from aether.models import MotionCommand
from aether.telemetry import (
    TelemetryRecorder,
    iter_events,
    iter_recorded_commands,
)


def test_records_timestamped_json_line(tmp_path):
    path = tmp_path / "logs" / "events.jsonl"
    recorder = TelemetryRecorder(path)
    recorder.record({"type": "test", "value": 42})

    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert "timestamp" in entry
    assert entry["event"] == {"type": "test", "value": 42}


def test_appends_multiple_events(tmp_path):
    path = tmp_path / "events.jsonl"
    recorder = TelemetryRecorder(path)
    recorder.record({"type": "start"})
    recorder.record({"type": "stop"})
    assert [entry["event"]["type"] for entry in iter_events(path)] == [
        "start",
        "stop",
    ]


def test_rejects_non_finite_json_values(tmp_path):
    recorder = TelemetryRecorder(tmp_path / "events.jsonl")
    with pytest.raises(ValueError):
        recorder.record({"value": float("nan")})


def test_reader_reports_malformed_line_number(tmp_path):
    path = tmp_path / "broken.jsonl"
    path.write_text('{"timestamp":"bad"}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="line 1"):
        list(iter_events(path))


def test_replays_recorded_commands_as_data_only(tmp_path):
    path = tmp_path / "commands.jsonl"
    recorder = TelemetryRecorder(path)
    recorder.record(
        {
            "type": "motion_command",
            "command": {
                "linear_mps": 0.15,
                "angular_radps": -0.7,
                "emergency_stop": False,
            },
        }
    )

    recorded = list(iter_recorded_commands(path))
    assert len(recorded) == 1
    assert recorded[0][1] == MotionCommand(linear=0.15, angular=-0.7)


def test_ignores_non_command_events_during_command_replay(tmp_path):
    path = tmp_path / "mixed.jsonl"
    recorder = TelemetryRecorder(path)
    recorder.record({"type": "navigation_decision", "state": "forward"})
    assert list(iter_recorded_commands(path)) == []


def test_rejects_non_finite_recorded_command(tmp_path):
    path = tmp_path / "invalid_command.jsonl"
    path.write_text(
        '{"timestamp":"2026-12-25T00:00:00+00:00",'
        '"event":{"type":"motion_command",'
        '"command":{"linear_mps":NaN,"angular_radps":0}}}\n',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="non-finite"):
        list(iter_recorded_commands(path))


def test_rejects_non_boolean_emergency_stop(tmp_path):
    path = tmp_path / "invalid_stop.jsonl"
    path.write_text(
        '{"timestamp":"2026-12-25T00:00:00+00:00",'
        '"event":{"type":"motion_command",'
        '"command":{"linear_mps":0,"angular_radps":0,'
        '"emergency_stop":"false"}}}\n',
        encoding="utf-8",
    )
    with pytest.raises(TypeError, match="boolean"):
        list(iter_recorded_commands(path))


def test_summarizes_recording_metrics(tmp_path):
    path = tmp_path / "summary.jsonl"
    path.write_text(
        "\\n".join(
            [
                '{"timestamp":"2026-12-25T10:00:00+00:00","event":{"type":"experiment_started"}}',
                '{"timestamp":"2026-12-25T10:00:01+00:00","event":{"type":"motion_command","command":{"linear_mps":0.2,"angular_radps":0}}}',
                '{"timestamp":"2026-12-25T10:00:03+00:00","event":{"type":"navigation_decision","state":"BLOCKED","sensors":{"left_m":0.1,"right_m":0.4}}}',
                '{"timestamp":"2026-12-25T10:00:04+00:00","event":{"type":"motion_command","command":{"linear_mps":0,"angular_radps":0}}}',
                '{"timestamp":"2026-12-25T10:00:06+00:00","event":{"type":"experiment_ended"}}',
            ]
        ) + "\\n",
        encoding="utf-8",
    )

    from aether.telemetry import summarize_recording

    summary = summarize_recording(path)
    assert summary["duration_s"] == 6.0
    assert summary["motion_command_count"] == 2
    assert summary["navigation_decision_count"] == 1
    assert summary["obstacle_encounters"] == 1
    assert summary["estimated_distance_m"] == 0.6
    assert summary["navigation_states"] == {"BLOCKED": 1}


def test_empty_recording_summary(tmp_path):
    from aether.telemetry import summarize_recording

    path = tmp_path / "empty.jsonl"
    path.write_text("", encoding="utf-8")
    assert summarize_recording(path)["duration_s"] == 0.0


def test_summary_rejects_invalid_obstacle_threshold(tmp_path):
    from aether.telemetry import summarize_recording

    path = tmp_path / "empty.jsonl"
    path.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        summarize_recording(path, obstacle_distance_m=-1)
