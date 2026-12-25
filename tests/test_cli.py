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


def test_interpret_cli_prints_validated_proposal(monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        ["aether", "interpret", "--instruction", "move forward slowly"],
    )

    main()

    output = json.loads(capsys.readouterr().out)
    assert output["accepted"] is True
    assert output["intent"]["action"] == "forward"
    assert output["intent"]["command"]["linear"] == 0.08


def test_interpret_cli_reports_unsupported_instruction(monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        ["aether", "interpret", "--instruction", "move forward when obstacle appears"],
    )

    main()

    output = json.loads(capsys.readouterr().out)
    assert output["accepted"] is False
    assert output["intent"] is None
