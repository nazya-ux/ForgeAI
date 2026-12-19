
import json
from pathlib import Path

from engines.controller.event_exporter import EventExporter


# Sample event history.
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
        "event_type": "PROGRAM_COUNTER_CHANGED",
        "component": "PC",
        "before": 0,
        "after": 1
    },
    {
        "sequence": 3,
        "event_type": "MEMORY_CHANGED",
        "component": "RAM[100]",
        "before": 0,
        "after": 30
    }
]


exporter = EventExporter()

output_file = "data/exports/test_events.json"

try:

    print("Exporting event history...")

    exported_path = exporter.export_to_json(
        event_history,
        output_file
    )

    print(f"Exported to: {exported_path}")

    # Verify that the file exists.
    assert Path(exported_path).exists()

    # Read the exported JSON.
    with open(exported_path, "r", encoding="utf-8") as file:
        imported_events = json.load(file)

    # Verify exported data matches original data.
    assert imported_events == event_history

    # Verify sequence numbers were preserved.
    assert [
        event["sequence"] for event in imported_events
    ] == [1, 2, 3]

    print("\nExported JSON contents:")

    for event in imported_events:
        print(event)

    print("\nEventExporter tests passed!")

finally:

    # Remove the test output so the test can be run repeatedly.
    output_path = Path(output_file)

    if output_path.exists():
        output_path.unlink()

    if output_path.parent.exists() and not any(output_path.parent.iterdir()):
        output_path.parent.rmdir()
