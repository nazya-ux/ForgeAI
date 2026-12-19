
from engines.controller.event_integrity_checker import EventIntegrityChecker


checker = EventIntegrityChecker()


# Create an initial CPU snapshot.
initial_snapshot = {
    "running": False,
    "halted": False,
    "pc": 0,
    "current_instruction": None,
    "registers": [0] * 8,
    "memory": [0] * 256,
    "execution_trace": []
}


# Create a consistent event history.
valid_history = [
    {
        "sequence": 1,
        "event_type": "PROGRAM_COUNTER_CHANGED",
        "component": "PC",
        "before": 0,
        "after": 1
    },
    {
        "sequence": 2,
        "event_type": "REGISTER_CHANGED",
        "component": "R1",
        "before": 0,
        "after": 10
    },
    {
        "sequence": 3,
        "event_type": "REGISTER_CHANGED",
        "component": "R1",
        "before": 10,
        "after": 30
    },
    {
        "sequence": 4,
        "event_type": "MEMORY_CHANGED",
        "component": "RAM[100]",
        "before": 0,
        "after": 30
    }
]


print("Step 1: Testing consistent event history...")

result = checker.check(valid_history, initial_snapshot)

assert result["valid"] is True
assert result["errors"] == []

assert result["reconstructed_state"]["pc"] == 1
assert result["reconstructed_state"]["registers"][1] == 30
assert result["reconstructed_state"]["memory"][100] == 30

print("Consistent history accepted.")
print("Final reconstructed R1:", result["reconstructed_state"]["registers"][1])


# Create an inconsistent event history.
invalid_history = [
    {
        "sequence": 1,
        "event_type": "REGISTER_CHANGED",
        "component": "R1",
        "before": 0,
        "after": 10
    },
    {
        "sequence": 2,
        "event_type": "REGISTER_CHANGED",
        "component": "R1",
        "before": 15,
        "after": 30
    }
]


print("\nStep 2: Testing inconsistent event history...")

result = checker.check(invalid_history, initial_snapshot)

assert result["valid"] is False
assert len(result["errors"]) == 1

error = result["errors"][0]

assert error["sequence"] == 2
assert error["component"] == "R1"
assert error["expected_before"] == 10
assert error["recorded_before"] == 15

print("Inconsistent history correctly detected.")
print("Detected error:", error)


# Test an empty event history.
print("\nStep 3: Testing empty event history...")

result = checker.check([], initial_snapshot)

assert result["valid"] is True
assert result["errors"] == []

print("Empty history accepted.")


print("\nEventIntegrityChecker tests passed!")
