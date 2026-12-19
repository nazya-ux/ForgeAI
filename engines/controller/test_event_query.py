
from engines.controller.event_query import EventQuery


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


query = EventQuery(event_history)


# Test 1: Search by event type and value.
results = query.search(
    event_type="REGISTER_CHANGED",
    value=30
)

print("\nRegister changes resulting in value 30:")

for event in results:
    print(event)

assert len(results) == 1
assert results[0]["component"] == "R1"


# Test 2: Search by component.
results = query.search(component="R1")

assert len(results) == 2


# Test 3: Search by component and value.
results = query.search(
    component="RAM[100]",
    value=30
)

assert len(results) == 1


# Test 4: Search for a value of zero.
results = query.search(value=0)

assert results == []


# Test 5: Search for a nonexistent combination.
results = query.search(
    event_type="MEMORY_CHANGED",
    component="R1"
)

assert results == []


# Test 6: No filters should return all events.
results = query.search()

assert len(results) == len(event_history)


print("\nAll combined EventQuery tests passed!")
