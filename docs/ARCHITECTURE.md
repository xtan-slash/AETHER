# AETHER Architecture

## Goal

AETHER is a modular robotics development platform. Components communicate through stable data models instead of depending directly on one simulator or hardware board.

## Current layers

1. **Core models:** typed motion commands and validation results.
2. **Command validation:** checks finite values and configured linear/angular speed limits.
3. **Safety and navigation:** front-sensor obstacle guard plus a timed reactive navigation state machine.
4. **Simulation adapter:** a first differential-drive Webots world and keyboard controller.
5. **Telemetry:** timestamped JSON Lines event recording.
6. **AI assistance:** planned layer for proposing commands, explaining behavior, and authoring experiments. AI output must pass through the same validation path.
7. **Vision:** planned perception layer for detection and tracking.

## Command flow

A user or higher-level module proposes a command. The core validates its values and configured limits. The safety layer may reject or replace a command based on sensor readings. An adapter translates the accepted command to simulator or hardware-specific controls. Events can be recorded by telemetry.

## Navigation behavior

The current navigation controller uses two front range readings. It moves forward when both sides are clear, turns away from a single blocked side for a configured duration, and stops when both sides are blocked or sensor data is invalid. It pauses after a turn to re-check the path.

This is local reactive obstacle avoidance, not mapping, localization, global path planning, or a guarantee of collision-free motion.

## Safety boundary

Core validation and reactive avoidance are software safeguards, not a safety-rated control system. Real robots require independent hardware limits, a physical emergency stop, safe power design, supervised testing, and application-specific risk assessment. AI-generated output must never bypass validation.

## Verification status

Python unit tests and linting run in GitHub Actions. The Webots world and controller are committed, but have not yet been executed in Webots. Simulation behavior must be verified before treating the adapter as tested.
