
from pathlib import Path

from engines.controller.event_exporter import EventExporter
from engines.controller.event_importer import EventImporter
from engines.controller.event_replay import EventReplay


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


output_file = Path("data/exports/replay_test.json")

exporter = EventExporter()
importer = EventImporter()


try:

    # 1. Export the original event history.
    print("Step 1: Exporting event history...")

    exporter.export_to_json(
        event_history,
        output_file
    )

    print("Export successful.")

    # 2. Import the saved event history.
    print("\nStep 2: Importing event history...")

    recovered_history = importer.import_from_json(
        output_file
    )

    assert recovered_history == event_history

    print("Import successful.")

    # 3. Replay the recovered history.
    print("\nStep 3: Replaying recovered events...")

    replay = EventReplay(recovered_history)

    replayed_events = replay.replay_all()

    assert len(replayed_events) == 6

    print("Replay successful.")

    # 4. Verify reconstructed CPU state.
    state = replay.reconstructed_state

    assert state["pc"] == 1
    assert state["registers"]["R1"] == 30
    assert state["registers"]["R2"] == 20
    assert state["memory"]["RAM[100]"] == 30
    assert state["halted"] is True

    print("\nReconstructed CPU state:")
    print(state)

    print("\nComplete export-import-replay integration passed!")

finally:

    if output_file.exists():
        output_file.unlink()

    if output_file.parent.exists() and not any(
        output_file.parent.iterdir()
    ):
        output_file.parent.rmdir()
