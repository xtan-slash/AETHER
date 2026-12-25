"""Keyboard controller connected to AETHER's validated motion-command core."""

import sys
from pathlib import Path

from controller import Keyboard, Robot

# Make the repository's src package available when Webots launches this controller.
REPOSITORY_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from aether.models import MotionCommand  # noqa: E402
from aether.validation import validate_command  # noqa: E402

WHEEL_RADIUS = 0.055  # metres
WHEEL_TRACK = 0.30  # distance between wheel centres, metres
LINEAR_INPUT = 0.15  # m/s
ANGULAR_INPUT = 0.7  # rad/s


def main() -> None:
    robot = Robot()
    time_step = int(robot.getBasicTimeStep())

    left_motor = robot.getDevice("left_motor")
    right_motor = robot.getDevice("right_motor")

    left_motor.setPosition(float("inf"))
    right_motor.setPosition(float("inf"))
    left_motor.setVelocity(0.0)
    right_motor.setVelocity(0.0)

    keyboard = Keyboard()
    keyboard.enable(time_step)

    print("AETHER differential-drive controller ready.")
    print("Arrow keys: drive | Space: stop")
    print("Motion requests pass through AETHER command validation.")
    active_key = -1

    while robot.step(time_step) != -1:
        key = keyboard.getKey()
        if key != -1:
            active_key = -1 if key == ord(" ") else key

        linear = 0.0
        angular = 0.0

        if active_key == Keyboard.UP:
            linear = LINEAR_INPUT
        elif active_key == Keyboard.DOWN:
            linear = -LINEAR_INPUT
        elif active_key == Keyboard.LEFT:
            angular = ANGULAR_INPUT
        elif active_key == Keyboard.RIGHT:
            angular = -ANGULAR_INPUT

        command = MotionCommand(linear=linear, angular=angular)
        validation = validate_command(command)

        if validation.valid:
            left_linear = command.linear - (command.angular * WHEEL_TRACK / 2.0)
            right_linear = command.linear + (command.angular * WHEEL_TRACK / 2.0)
            left_speed = left_linear / WHEEL_RADIUS
            right_speed = right_linear / WHEEL_RADIUS
        else:
            left_speed = 0.0
            right_speed = 0.0
            print(f"Rejected motion request: {validation.message}")

        left_motor.setVelocity(left_speed)
        right_motor.setVelocity(right_speed)


if __name__ == "__main__":
    main()
