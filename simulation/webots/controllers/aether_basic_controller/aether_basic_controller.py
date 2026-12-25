"""Keyboard controller with reactive front obstacle avoidance."""

import sys
from pathlib import Path

from controller import Keyboard, Robot

# Make the repository's src package available when Webots launches this controller.
REPOSITORY_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from aether.models import MotionCommand
from aether.safety import choose_avoidance_command
from aether.validation import validate_command

WHEEL_RADIUS = 0.055  # metres
WHEEL_TRACK = 0.30  # distance between wheel centres, metres
LINEAR_INPUT = 0.15  # m/s
ANGULAR_INPUT = 0.7  # rad/s
OBSTACLE_STOP_DISTANCE = 0.25  # metres
SENSOR_MAX_RANGE = 0.5  # metres, defined by the Webots lookup table


def sensor_value_to_distance(value: float) -> float:
    """Convert the configured 0..1000 sensor response into metres."""
    return SENSOR_MAX_RANGE * (1.0 - max(0.0, min(1000.0, value)) / 1000.0)


def main() -> None:
    robot = Robot()
    time_step = int(robot.getBasicTimeStep())

    left_motor = robot.getDevice("left_motor")
    right_motor = robot.getDevice("right_motor")
    left_sensor = robot.getDevice("front_left_sensor")
    right_sensor = robot.getDevice("front_right_sensor")

    left_motor.setPosition(float("inf"))
    right_motor.setPosition(float("inf"))
    left_motor.setVelocity(0.0)
    right_motor.setVelocity(0.0)

    left_sensor.enable(time_step)
    right_sensor.enable(time_step)

    keyboard = Keyboard()
    keyboard.enable(time_step)

    print("AETHER differential-drive controller ready.")
    print("Arrow keys: drive | Space: stop")
    print("Autonomous reactive avoidance is active while driving forward.")
    active_key = -1

    while robot.step(time_step) != -1:
        key = keyboard.getKey()
        if key != -1:
            active_key = -1 if key == ord(" ") else key

        requested = MotionCommand()
        if active_key == Keyboard.UP:
            requested = MotionCommand(linear=LINEAR_INPUT)
        elif active_key == Keyboard.DOWN:
            requested = MotionCommand(linear=-LINEAR_INPUT)
        elif active_key == Keyboard.LEFT:
            requested = MotionCommand(angular=ANGULAR_INPUT)
        elif active_key == Keyboard.RIGHT:
            requested = MotionCommand(angular=-ANGULAR_INPUT)

        validation = validate_command(requested)
        if not validation.valid:
            command = MotionCommand()
            print(f"Rejected motion request: {validation.message}")
        elif requested.linear > 0:
            left_distance = sensor_value_to_distance(left_sensor.getValue())
            right_distance = sensor_value_to_distance(right_sensor.getValue())
            command, status = choose_avoidance_command(
                left_distance,
                right_distance,
                forward_speed_mps=LINEAR_INPUT,
                turn_speed_radps=ANGULAR_INPUT,
                stop_distance_m=OBSTACLE_STOP_DISTANCE,
            )
            if command.angular != 0.0 or command.linear == 0.0:
                print(status)
        else:
            command = requested

        left_linear = command.linear - (command.angular * WHEEL_TRACK / 2.0)
        right_linear = command.linear + (command.angular * WHEEL_TRACK / 2.0)
        left_motor.setVelocity(left_linear / WHEEL_RADIUS)
        right_motor.setVelocity(right_linear / WHEEL_RADIUS)


if __name__ == "__main__":
    main()
