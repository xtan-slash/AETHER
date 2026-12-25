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

Forward movement is blocked when either front sensor reports an obstacle at or closer than 0.25 m. Missing or invalid sensor readings also block forward movement. The guard currently applies only to forward motion; it does not provide full collision avoidance or a physical emergency stop.

The controller converts keyboard input into AETHER `MotionCommand` objects and validates them with the shared Python core. While moving forward, the two front sensors drive a simple reactive policy: turn away from a one-sided obstacle, move forward when both sides are clear, and stop when both sides are blocked or sensor data is invalid. Accepted chassis velocities are converted into left/right wheel speeds.

## Robot dimensions

The first model is a compact educational platform with a rectangular chassis and two driven wheels. Dimensions and motor limits are starting values for simulation, not manufacturing specifications.

## Current limitations

- Front obstacle sensing and a simple reactive left/right avoidance policy are implemented. This is not global path planning or a guarantee of collision-free navigation.
- No ROS 2 connection yet.
- No physical hardware interface yet.
- The software stop command is not a physical emergency stop.

If Webots reports a world-file or controller error, capture the exact message and share it before changing the model. The sensor-equipped world and controller have been authored but have not yet been executed in Webots.
