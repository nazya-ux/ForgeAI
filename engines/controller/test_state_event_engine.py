
from engines.controller.state_event_engine import StateEventEngine


event_engine = StateEventEngine()


# Simulated changes detected by StateInspector.
changes = [
    {
        "component": "PC",
        "before": 0,
        "after": 1
    },
    {
        "component": "R1",
        "before": 0,
        "after": 10
    },
    {
        "component": "RAM[100]",
        "before": 0,
        "after": 30
    },
    {
        "component": "current_instruction",
        "before": "LOAD R1, 10",
        "after": "LOAD R2, 20"
    },
    {
        "component": "halted",
        "before": False,
        "after": True
    }
]


events = event_engine.generate_events(changes)


print("\nGenerated events:")

for event in events:
    print(event)


# Verify event generation.
assert len(events) == 5

assert events[0]["event_type"] == "PROGRAM_COUNTER_CHANGED"
assert events[1]["event_type"] == "REGISTER_CHANGED"
assert events[2]["event_type"] == "MEMORY_CHANGED"
assert events[3]["event_type"] == "INSTRUCTION_CHANGED"
assert events[4]["event_type"] == "CPU_HALTED_STATUS_CHANGED"

# Verify event history.
assert len(event_engine.events) == 5

print("\nAll StateEventEngine tests passed!")
