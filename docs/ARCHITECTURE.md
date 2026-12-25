# AETHER Architecture

## Goal

AETHER is designed as a modular robotics development platform. Its components should communicate through stable data models rather than depending directly on one simulator or hardware board.

## Initial layers

1. **Core models:** typed representations of commands, validation results, and robot state.
2. **Command engine:** validates proposed commands against configurable limits before dispatch.
3. **Adapters:** translate validated commands to a simulator or hardware-specific interface. The first adapter target is Webots.
4. **Telemetry:** records timestamped events for later inspection and replay.
5. **AI assistance:** a future layer that can propose commands, explain behavior, and help users author experiments. AI output must pass through the same validation path as other commands.
6. **Vision:** a future perception layer for detection and tracking.

## Command flow

A user or higher-level module proposes a command. The core validates its values and configured limits. Only valid commands may be passed to an adapter. The adapter reports resulting state and events, which can be recorded by telemetry.

## Safety boundary

Core validation is a software safeguard, not a safety-rated control system. Real robots require independent hardware limits, a physical emergency stop, safe power design, supervised testing, and application-specific risk assessment. AI-generated output must never bypass validation.

## Current scope

The initial implementation contains command data models, validation, JSON Lines telemetry, a small CLI demonstration, and unit tests. Webots integration is planned, not yet implemented.
