# AETHER Webots Simulation

This folder contains the first AETHER differential-drive robot simulation.

## Requirements

- Webots R2023b or newer (the project has not yet been tested against every release).
- Python controller support enabled in your Webots installation.

## Open the world

1. Open Webots.
2. Select **File → Open World...**.
3. Open `simulation/webots/worlds/aether_diff_drive.wbt` from this repository.
4. Press **Play** to start the simulation.

The robot controller is named `aether_basic_controller`. Webots resolves it from the matching folder under `simulation/webots/controllers/`.

## Keyboard controls

| Key | Action |
|---|---|
| Up arrow | Move forward |
| Down arrow | Move backward |
| Left arrow | Turn left in place |
| Right arrow | Turn right in place |
| Space | Stop |

The controller uses a simple differential-drive mapping. The initial wheel speed is deliberately conservative for simulation.

## Robot dimensions

The first model is a compact educational platform with a rectangular chassis and two driven wheels. Dimensions and motor limits are starting values for simulation, not manufacturing specifications.

## Current limitations

- No obstacle sensors or autonomous navigation yet.
- No ROS 2 connection yet.
- No physical hardware interface yet.
- The keyboard controller is a standalone Webots demonstration. It is not yet connected to AETHER's Python command-validation package.
- The software stop command is not a physical emergency stop.

If Webots reports a world-file or controller error, capture the exact message and share it before changing the model. This initial world has been authored but has not yet been executed in Webots.
