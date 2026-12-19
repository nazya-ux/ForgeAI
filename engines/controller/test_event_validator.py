
from engines.controller.event_validator import EventValidator


validator = EventValidator()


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
        "event_type": "MEMORY_CHANGED",
        "component": "RAM[100]",
        "before": 0,
        "after": 30
    },
    {
        "sequence": 4,
        "event_type": "CPU_HALTED_STATUS_CHANGED",
        "component": "halted",
        "before": False,
        "after": True
    },
    {
        "sequence": 5,
        "event_type": "EXECUTION_TRACE_CHANGED",
        "component": "execution_trace",
        "before": [],
        "after": ["LOAD R1, 10"]
    }
]


# Test valid history.
print("Testing valid event history...")

assert validator.validate(valid_history) is True

print("Valid history accepted.")


# Test empty history.
print("\nTesting empty history...")

assert validator.validate([]) is True

print("Empty history accepted.")


# Helper to verify invalid histories.
def expect_invalid(history, description):

    try:
        validator.validate(history)

    except ValueError as error:
        print(f"{description}: correctly rejected.")
        print("Reason:", error)

    else:
        raise AssertionError(
            f"{description} should have been rejected."
        )


# Test incorrect sequence.
print("\nTesting invalid sequence...")

invalid_sequence = [
    {
        "sequence": 2,
        "event_type": "REGISTER_CHANGED",
        "component": "R1",
        "before": 0,
        "after": 10
    }
]

expect_invalid(invalid_sequence, "Invalid sequence")


# Test unknown event type.
print("\nTesting unknown event type...")

invalid_type = [
    {
        "sequence": 1,
        "event_type": "MAGIC_EVENT",
        "component": "R1",
        "before": 0,
        "after": 10
    }
]

expect_invalid(invalid_type, "Unknown event type")


# Test component mismatch.
print("\nTesting component mismatch...")

invalid_component = [
    {
        "sequence": 1,
        "event_type": "REGISTER_CHANGED",
        "component": "RAM[100]",
        "before": 0,
        "after": 10
    }
]

expect_invalid(invalid_component, "Component mismatch")


# Test missing field.
print("\nTesting missing field...")

invalid_structure = [
    {
        "sequence": 1,
        "event_type": "REGISTER_CHANGED",
        "component": "R1",
        "before": 0
    }
]

expect_invalid(invalid_structure, "Missing field")


# Test invalid sequence type.
print("\nTesting invalid sequence type...")

invalid_sequence_type = [
    {
        "sequence": True,
        "event_type": "REGISTER_CHANGED",
        "component": "R1",
        "before": 0,
        "after": 10
    }
]

expect_invalid(invalid_sequence_type, "Invalid sequence type")


# Test invalid history container.
print("\nTesting invalid history container...")

expect_invalid({}, "Invalid history container")


print("\nEventValidator tests passed!")
