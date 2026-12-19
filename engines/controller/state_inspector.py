
from copy import deepcopy


class StateInspector:

    def __init__(self):
        self.previous_snapshot = None

    def inspect(self, current_snapshot):
        """
        Compare CPU snapshots and detect all state changes.
        """

        changes = []

        # First snapshot establishes the baseline.
        if self.previous_snapshot is None:
            self.previous_snapshot = deepcopy(current_snapshot)
            return changes

        previous = self.previous_snapshot

        # Check program counter.
        if previous["pc"] != current_snapshot["pc"]:
            changes.append({
                "component": "PC",
                "before": previous["pc"],
                "after": current_snapshot["pc"]
            })

        # Check registers.
        for index, (old_value, new_value) in enumerate(
            zip(previous["registers"], current_snapshot["registers"])
        ):

            if old_value != new_value:
                changes.append({
                    "component": f"R{index}",
                    "before": old_value,
                    "after": new_value
                })

        # Check memory.
        for address, (old_value, new_value) in enumerate(
            zip(previous["memory"], current_snapshot["memory"])
        ):

            if old_value != new_value:
                changes.append({
                    "component": f"RAM[{address}]",
                    "before": old_value,
                    "after": new_value
                })

        # Check other CPU state fields.
        for key in (
            "current_instruction",
            "running",
            "halted",
            "execution_trace"
        ):

            if previous[key] != current_snapshot[key]:
                changes.append({
                    "component": key,
                    "before": previous[key],
                    "after": current_snapshot[key]
                })

        # Save an independent copy of the current snapshot.
        self.previous_snapshot = deepcopy(current_snapshot)

        return changes
