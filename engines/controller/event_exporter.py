
import json
from pathlib import Path


class EventExporter:

    def export_to_json(self, event_history, file_path):
        """
        Export event history to a JSON file.
        """

        # Convert the file path into a Path object.
        output_path = Path(file_path)

        # Create the parent directory if it does not exist.
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Write the event history into the JSON file.
        with output_path.open("w", encoding="utf-8") as file:

            json.dump(
                event_history,
                file,
                indent=4,
                ensure_ascii=False
            )

        return str(output_path)
