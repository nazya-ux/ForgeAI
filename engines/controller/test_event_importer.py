
import json
from pathlib import Path

from engines.controller.event_exporter import EventExporter
from engines.controller.event_importer import EventImporter


test_file = Path("data/exports/test_event_history.json")

exporter = EventExporter()
importer = EventImporter()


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
    }
]


try:
    print("Step 1: Exporting valid event history...")

    exporter.export_to_json(valid_history, test_file)

    print("Export successful.")

    print("\nStep 2: Importing valid event history...")

    recovered_history = importer.import_from_json(test_file)

    assert recovered_history == valid_history

    print("Import successful.")
    print("Valid history preserved.")

    print("\nStep 3: Testing corrupted event history...")

    corrupted_history = [
        {
            "sequence": 3,
            "event_type": "REGISTER_CHANGED",
            "component": "R1",
            "before": 0,
            "after": 20
        }
    ]

    with test_file.open("w", encoding="utf-8") as file:
        json.dump(corrupted_history, file, indent=4)

    try:
        importer.import_from_json(test_file)

    except ValueError as error:
        print("Corrupted history correctly rejected.")
        print("Reason:", error)

    else:
        raise AssertionError(
            "Importer accepted corrupted event history."
        )

    print("\nStep 4: Testing missing file...")

    missing_file = Path("data/exports/nonexistent.json")

    try:
        importer.import_from_json(missing_file)

    except FileNotFoundError:
        print("Missing file correctly rejected.")

    else:
        raise AssertionError(
            "Importer accepted a nonexistent file."
        )

    print("\nEventImporter integration tests passed!")

finally:
    if test_file.exists():
        test_file.unlink()

    if test_file.parent.exists() and not any(test_file.parent.iterdir()):
        test_file.parent.rmdir()
