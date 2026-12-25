"""Command-line entry point for AETHER."""

import argparse
import json

from aether.command_parser import parse_instruction
from aether.models import MotionCommand
from aether.telemetry import TelemetryRecorder, summarize_recording
from aether.validation import validate_command


def main() -> None:
    parser = argparse.ArgumentParser(prog="aether", description="AETHER robotics tools")
    parser.add_argument("command", choices=["demo", "summary", "interpret"], help="Tool to run")
    parser.add_argument(
        "--log",
        default="aether-demo.jsonl",
        help="Telemetry input or output path",
    )
    parser.add_argument(
        "--instruction",
        help="Natural-language motion proposal for the interpret command",
    )
    args = parser.parse_args()

    if args.command == "interpret":
        if not args.instruction:
            parser.error("interpret requires --instruction")
        result = parse_instruction(args.instruction)
        payload = {
            "accepted": result.accepted,
            "message": result.message,
            "intent": None,
        }
        if result.intent is not None:
            payload["intent"] = {
                "action": result.intent.action,
                "command": result.intent.command.__dict__,
                "explanation": result.intent.explanation,
            }
        print(json.dumps(payload, indent=2))
        return

    if args.command == "summary":
        print(json.dumps(summarize_recording(args.log), indent=2))
        return

    command = MotionCommand(linear=0.2, angular=0.1)
    result = validate_command(command)
    print(json.dumps({"command": command.__dict__, "validation": result.__dict__}, indent=2))

    recorder = TelemetryRecorder(args.log)
    recorder.record(
        {
            "type": "command_validation",
            "command": command.__dict__,
            "valid": result.valid,
        }
    )
    print(f"Telemetry written to {args.log}")
