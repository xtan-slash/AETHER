"""Keyboard controller for the first AETHER Webots robot."""

from controller import Keyboard, Robot


MAX_WHEEL_SPEED = 4.0  # rad/s; kept below the motor's configured maximum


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

    while robot.step(time_step) != -1:
        key = keyboard.getKey()
        left_speed = 0.0
        right_speed = 0.0

        if key == Keyboard.UP:
            left_speed = MAX_WHEEL_SPEED
            right_speed = MAX_WHEEL_SPEED
        elif key == Keyboard.DOWN:
            left_speed = -MAX_WHEEL_SPEED
            right_speed = -MAX_WHEEL_SPEED
        elif key == Keyboard.LEFT:
            left_speed = -MAX_WHEEL_SPEED
            right_speed = MAX_WHEEL_SPEED
        elif key == Keyboard.RIGHT:
            left_speed = MAX_WHEEL_SPEED
            right_speed = -MAX_WHEEL_SPEED
        elif key == Keyboard.SPACE:
            left_speed = 0.0
            right_speed = 0.0

        left_motor.setVelocity(left_speed)
        right_motor.setVelocity(right_speed)


if __name__ == "__main__":
    main()
