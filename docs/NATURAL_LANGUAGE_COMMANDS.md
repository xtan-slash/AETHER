# Natural-language command proposals

AETHER includes a small deterministic parser for a deliberately limited set of
robot motion instructions. It converts supported phrases into structured
`MotionCommand` proposals and validates them against configured speed limits.

## Examples

```python
from aether.command_parser import parse_instruction

proposal = parse_instruction("move forward slowly")
if proposal.accepted:
    print(proposal.intent.command)
    print(proposal.intent.explanation)
else:
    print(proposal.message)
```

Supported actions are forward, backward, rotate/turn left, rotate/turn right,
and stop. Optional speed words are slow/carefully (0.08), normal (0.15), and
fast (0.25). Rotational speed is twice the selected speed value.

## Command-line usage

```bash
aether interpret --instruction "move forward slowly"
```

The command prints a JSON proposal. It does not execute motion.

## Safety boundary

- This parser is deterministic and local. It does not call an LLM.
- It only returns a proposal. It never talks to Webots, a motor driver, or
  physical hardware.
- Unsupported, conditional, chained, or ambiguous instructions are rejected.
- Every motion proposal passes through `validate_command`.
- The stop proposal is a software-level request, not a physical emergency stop.
- A future execution layer must independently enforce interlocks, obstacle
  checks, operator approval, and hardware limits.
