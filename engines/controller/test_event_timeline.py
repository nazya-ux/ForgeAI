
from engines.controller.event_timeline import EventTimeline


event_history = [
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
        "component": "R2",
        "before": 0,
        "after": 20
    },
    {
        "sequence": 4,
        "event_type": "REGISTER_CHANGED",
        "component": "R1",
        "before": 10,
        "after": 30
    },
    {
        "sequence": 5,
        "event_type": "MEMORY_CHANGED",
        "component": "RAM[100]",
        "before": 0,
        "after": 30
    },
    {
        "sequence": 6,
        "event_type": "CPU_HALTED_STATUS_CHANGED",
        "component": "halted",
        "before": False,
        "after": True
    }
]


timeline = EventTimeline(event_history)


# Test first and last events.
print("Testing first and last events...")

assert timeline.get_first_event()["sequence"] == 1
assert timeline.get_last_event()["sequence"] == 6

print("First and last event tests passed.")


# Test sequence range.
print("\nTesting sequence range...")

events = timeline.get_events_between(2, 4)

assert len(events) == 3
assert events[0]["sequence"] == 2
assert events[-1]["sequence"] == 4

print("Sequence range tests passed.")


# Test component timeline.
print("\nTesting component timeline...")

r1_history = timeline.get_component_timeline("R1")

assert len(r1_history) == 2
assert r1_history[0]["after"] == 10
assert r1_history[1]["after"] == 30

print("R1 history:")

for event in r1_history:
    print(event)


# Test event count.
print("\nTesting event count...")

assert timeline.get_event_count() == 6

print("Event count:", timeline.get_event_count())


# Test unique components.
print("\nTesting unique components...")

components = timeline.get_unique_components()

assert components == [
    "PC",
    "R1",
    "R2",
    "RAM[100]",
    "halted"
]

print("Components:", components)


# Test summary.
print("\nTesting timeline summary...")

summary = timeline.get_timeline_summary()

assert summary["total_events"] == 6
assert summary["first_event"]["sequence"] == 1
assert summary["last_event"]["sequence"] == 6

print(summary)


# Test empty history.
print("\nTesting empty timeline...")

empty_timeline = EventTimeline([])

assert empty_timeline.get_first_event() is None
assert empty_timeline.get_last_event() is None
assert empty_timeline.get_event_count() == 0
assert empty_timeline.get_unique_components() == []

print("Empty timeline tests passed.")

print("\nEventTimeline tests passed!")
