
from engines.controller.event_replay import EventReplay


# Simulate a complete initial CPU snapshot.
initial_snapshot = {
    "running": False,
    "halted": False,
    "pc": 0,
    "current_instruction": "LOAD R1, 10",
    "registers": [0, 0, 0, 0, 0, 0, 0, 0],
    "memory": [0] * 256,
    "execution_trace": []
}


event_history = [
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
        "component": "R2",
        "before": 0,
        "after": 20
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
    },
    {
        "sequence": 5,
        "event_type": "CPU_HALTED_STATUS_CHANGED",
        "component": "halted",
        "before": False,
        "after": True
    }
]


replay = EventReplay(event_history, initial_snapshot)


# Test individual event playback.
print("Testing individual event playback...")

event = replay.replay_next()

assert event["sequence"] == 1
assert replay.reconstructed_state["registers"][1] == 10

event = replay.replay_next()

assert event["sequence"] == 2
assert replay.reconstructed_state["registers"][2] == 20

print("Individual playback passed.")


# Test complete replay.
print("\nTesting complete replay...")

remaining_events = replay.replay_all()

assert len(remaining_events) == 3

state = replay.reconstructed_state

assert state["registers"][1] == 30
assert state["registers"][2] == 20
assert state["memory"][100] == 30
assert state["halted"] is True

print("Complete replay passed.")


# Verify unchanged registers are preserved.
print("\nTesting unchanged CPU components...")

assert len(state["registers"]) == 8
assert state["registers"][0] == 0
assert state["registers"][3] == 0

assert len(state["memory"]) == 256
assert state["memory"][0] == 0
assert state["memory"][200] == 0

print("Unchanged components preserved.")


# Test reset.
print("\nTesting replay reset...")

replay.reset()

state = replay.reconstructed_state

assert replay.current_index == 0
assert state["registers"][1] == 0
assert state["registers"][2] == 0
assert state["memory"][100] == 0
assert state["halted"] is False

assert len(state["registers"]) == 8
assert len(state["memory"]) == 256

print("Reset passed.")


# Verify replay works again after reset.
print("\nTesting replay after reset...")

replay.replay_all()

assert replay.reconstructed_state["registers"][1] == 30
assert replay.reconstructed_state["memory"][100] == 30

print("Replay after reset passed.")

print("\nSnapshot-aware EventReplay tests passed!")
