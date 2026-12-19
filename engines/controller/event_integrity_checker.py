
from copy import deepcopy


class EventIntegrityChecker:

    def check(self, event_history, initial_snapshot):
        """
        Check whether consecutive events are consistent
        with the previous state of each component.
        """

        current_state = deepcopy(initial_snapshot)
        errors = []

        for event in event_history:

            component = event["component"]
            expected_before = event["before"]
            actual_before = self._get_component_value(
                current_state,
                component
            )

            # Check whether the event starts from the current state.
            if actual_before != expected_before:
                errors.append({
                    "sequence": event["sequence"],
                    "component": component,
                    "expected_before": actual_before,
                    "recorded_before": expected_before
                })

            # Apply the event's new value.
            self._apply_event(
                current_state,
                component,
                event["after"]
            )

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "reconstructed_state": current_state
        }

    def _get_component_value(self, state, component):

        if component == "PC":
            return state["pc"]

        if component.startswith("R") and component[1:].isdigit():
            index = int(component[1:])
            return state["registers"][index]

        if component.startswith("RAM[") and component.endswith("]"):
            address = int(component[4:-1])
            return state["memory"][address]

        if component in (
            "current_instruction",
            "running",
            "halted",
            "execution_trace"
        ):
            return state[component]

        return None

    def _apply_event(self, state, component, value):

        value = deepcopy(value)

        if component == "PC":
            state["pc"] = value

        elif component.startswith("R") and component[1:].isdigit():
            index = int(component[1:])
            state["registers"][index] = value

        elif component.startswith("RAM[") and component.endswith("]"):
            address = int(component[4:-1])
            state["memory"][address] = value

        elif component in (
            "current_instruction",
            "running",
            "halted",
            "execution_trace"
        ):
            state[component] = value
