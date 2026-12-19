
import json
from pathlib import Path

from engines.controller.event_validator import EventValidator


class EventImporter:

    def __init__(self):
        self.validator = EventValidator()

    def import_from_json(self, file_path):
        input_path = Path(file_path)

        if not input_path.exists():
            raise FileNotFoundError(
                f"Event history file not found: {input_path}"
            )

        with input_path.open("r", encoding="utf-8") as file:
            event_history = json.load(file)

        # Validate the imported event history.
        self.validator.validate(event_history)

        return event_history
