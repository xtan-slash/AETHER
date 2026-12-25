"""Command-line entry point for AETHER."""

import argparse
import json

from aether.models import MotionCommand
from aether.telemetry import TelemetryRecorder
from aether.validation import validate_command


def main() -> None:
    parser = argparse.ArgumentParser(prog="aether", description="AETHER robotics tools")
    parser.add_argument("command", choices=["demo"], help="Demo to run")
    parser.add_argument("--log", default="aether-demo.jsonl", help="Telemetry output path")
    args = parser.parse_args()

    command = MotionCommand(linear=0.2, angular=0.1)
    result = validate_command(command)
    print(json.dumps({"command": command.__dict__, "validation": result.__dict__}, indent=2))

    recorder = TelemetryRecorder(args.log)
    recorder.record({"type": "command_validation", "command": command.__dict__, "valid": result.valid})
    print(f"Telemetry written to {args.log}")
