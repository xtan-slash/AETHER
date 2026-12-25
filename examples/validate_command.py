"""Example: validate a proposed robot motion command."""

from aether.models import MotionCommand
from aether.validation import validate_command

command = MotionCommand(linear=0.25, angular=0.2)
result = validate_command(command)

print(f"Valid: {result.valid}")
print(result.message)
