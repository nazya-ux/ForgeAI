
from engines.controller.state_inspector import StateInspector


inspector = StateInspector()


# Create the initial CPU snapshot.
initial_snapshot = {
    "running": False,
    "halted": False,
    "pc": 0,
    "current_instruction": "LOAD R1, 10",
    "registers": [0, 0, 0, 0, 0, 0, 0, 0],
    "memory": [0] * 256,
    "execution_trace": []
}


# First inspection establishes the baseline.
changes = inspector.inspect(initial_snapshot)

assert changes == []

print("Initial snapshot established.")


# Simulate the CPU after executing LOAD R1, 10.
next_snapshot = {
    "running": False,
    "halted": False,
    "pc": 1,
    "current_instruction": "LOAD R2, 20",
    "registers": [0, 10, 0, 0, 0, 0, 0, 0],
    "memory": [0] * 256,
    "execution_trace": [
        "1 | LOAD R1, 10 | R1: 0 -> 10 | PC: 0 -> 1"
    ]
}


changes = inspector.inspect(next_snapshot)

print("\nDetected changes:")

for change in changes:
    print(change)


# Verify detected changes.
assert len(changes) == 3

assert changes[0] == {
    "component": "PC",
    "before": 0,
    "after": 1
}

assert changes[1] == {
    "component": "R1",
    "before": 0,
    "after": 10
}
assert changes[2] == {
    "component": "current_instruction",
    "before": "LOAD R1, 10",
    "after": "LOAD R2, 20"
}

# Simulate the CPU after executing STORE R1, 100.
third_snapshot = {
    "running": False,
    "halted": False,
    "pc": 4,
    "current_instruction": "HALT",
    "registers": [0, 30, 20, 0, 0, 0, 0, 0],
    "memory": [
        30 if address == 100 else 0
        for address in range(256)
    ],
    "execution_trace": []
}


changes = inspector.inspect(third_snapshot)

print("\nDetected multiple changes:")

for change in changes:
    print(change)


# Verify PC, register and memory changes.
assert any(
    change["component"] == "PC"
    for change in changes
)

assert any(
    change["component"] == "R1"
    for change in changes
)

assert any(
    change["component"] == "R2"
    for change in changes
)

assert any(
    change["component"] == "RAM[100]"
    for change in changes
)

# Simulate the CPU after executing HALT.
halted_snapshot = {
    "running": False,
    "halted": True,
    "pc": 4,
    "current_instruction": None,
    "registers": [0, 30, 20, 0, 0, 0, 0, 0],
    "memory": [
        30 if address == 100 else 0
        for address in range(256)
    ],
    "execution_trace": []
}

changes = inspector.inspect(halted_snapshot)

print("\nDetected HALT changes:")

for change in changes:
    print(change)

assert any(
    change["component"] == "halted"
    and change["after"] is True
    for change in changes
)

assert any(
    change["component"] == "current_instruction"
    and change["after"] is None
    for change in changes
)


print("\nAll StateInspector tests passed!")
