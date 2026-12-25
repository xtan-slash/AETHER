# AETHER

An open-source AI-powered robotics development and digital-twin platform.

AETHER connects robot control, simulation, computer vision, AI-assisted workflows, telemetry, and physical hardware through a modular Python-first architecture.

## Project status

Early development. The repository now contains a Python command core, validation, obstacle-response logic, a timed reactive navigation state machine, telemetry recording, and a first differential-drive Webots world/controller.

Python tests and linting are checked by GitHub Actions. The Webots world/controller still need a live simulation test.

## Current capabilities

- **Core:** simulator-independent motion commands and validation.
- **Safety:** front-sensor obstacle guard and fail-safe handling of invalid readings.
- **Navigation:** timed reactive turning with a path re-check before forward motion resumes.
- **Simulation:** initial Webots differential-drive world and keyboard controller.
- **Telemetry:** timestamped JSON Lines recording, offline command extraction, and experiment summaries.

## Experiment telemetry\n\nWebots runs are recorded as timestamped JSONL files outside the repository. A Python reader can inspect events and extract recorded motion commands for offline analysis. Command extraction does not actuate a robot. See [docs/TELEMETRY.md](docs/TELEMETRY.md).\n\n## Natural-language command proposals

A deterministic local parser converts a small set of plain-language movement
requests into validated command proposals. Try
`aether interpret --instruction "move forward slowly"`. Unsupported or ambiguous
instructions are rejected, and parsing never executes robot motion. See
[docs/NATURAL_LANGUAGE_COMMANDS.md](docs/NATURAL_LANGUAGE_COMMANDS.md).

## Planned modules

- **AI:** local-first natural-language assistance that proposes and explains robot actions.
- **Vision:** object detection and tracking.
- **Telemetry tools:** experiment inspection, metrics, and replay.
- **Hardware:** carefully bounded Arduino and ESP32 integrations.
- **Additional simulators:** explore ROS 2 and Gazebo after the first simulator workflow is verified.

## Development principles

- Python-first and modular.
- Local-first where practical.
- Explainable commands and explicit validation.
- Simulation before physical hardware testing.
- Safety limits must be enforced independently on real hardware.

## Roadmap

1. Establish the Python package and command-validation foundation.
2. Build and verify the differential-drive robot in Webots.
3. Connect the simulator to reusable command, safety, and navigation modules.
4. Add telemetry inspection and replay.
5. Explore vision and AI-assisted control.
6. Add carefully bounded hardware integrations.

## Safety

AETHER is a development and research project. Software-level stop requests are not a substitute for a physical emergency-stop circuit, hardware interlocks, supervision, or a risk assessment. Never test unverified control software on hazardous or powerful machinery.

## License

MIT License. See [LICENSE](LICENSE).

## Contributing

Contributions, issues, and constructive feedback are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).
