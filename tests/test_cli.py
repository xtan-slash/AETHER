import json

from aether.cli import main


def test_summary_cli_prints_metrics(tmp_path, monkeypatch, capsys):
    recording = tmp_path / "run.jsonl"
    recording.write_text(
        '{"timestamp":"2026-12-25T10:00:00+00:00",'
        '"event":{"type":"experiment_started"}}\n'
        '{"timestamp":"2026-12-25T10:00:02+00:00",'
        '"event":{"type":"experiment_ended"}}\n',
        encoding="utf-8",
    )
    monkeypatch.setattr(
        "sys.argv",
        ["aether", "summary", "--log", str(recording)],
    )

    main()

    output = json.loads(capsys.readouterr().out)
    assert output["duration_s"] == 2.0
    assert output["motion_command_count"] == 0
