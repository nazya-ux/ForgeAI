from engines.controller.event_logger import EventLogger


logger = EventLogger()


# Simulated events from StateEventEngine.
events = [
    {
        "event_type": "REGISTER_CHANGED",
        "component": "R1",
        "before": 0,
        "after": 10
    },
    {
        "event_type": "PROGRAM_COUNTER_CHANGED",
        "component": "PC",
        "before": 0,
        "after": 1
    },
    {
        "event_type": "MEMORY_CHANGED",
        "component": "RAM[100]",
        "before": 0,
        "after": 30
    }
]


logged_events = logger.log_events(events)


print("\nLogged events:")

for event in logged_events:
    print(event)


# Verify event count.
assert len(logged_events) == 3

# Verify sequence numbers.
assert logged_events[0]["sequence"] == 1
assert logged_events[1]["sequence"] == 2
assert logged_events[2]["sequence"] == 3

# Verify event history.
assert len(logger.event_history) == 3

# Verify chronological order.
assert logger.event_history[0]["component"] == "R1"
assert logger.event_history[1]["component"] == "PC"
assert logger.event_history[2]["component"] == "RAM[100]"


# Log another event to verify numbering continues.
additional_event = [
    {
        "event_type": "CPU_HALTED_STATUS_CHANGED",
        "component": "halted",
        "before": False,
        "after": True
    }
]

new_events = logger.log_events(additional_event)

assert new_events[0]["sequence"] == 4
assert len(logger.event_history) == 4


print("\nAll EventLogger tests passed!")
