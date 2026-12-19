
class EventValidator:

    VALID_EVENT_TYPES = {
        "PROGRAM_COUNTER_CHANGED",
        "REGISTER_CHANGED",
        "MEMORY_CHANGED",
        "INSTRUCTION_CHANGED",
        "CPU_RUNNING_STATUS_CHANGED",
        "CPU_HALTED_STATUS_CHANGED",
        "EXECUTION_TRACE_CHANGED",
        "UNKNOWN_STATE_CHANGE"
    }

    REQUIRED_FIELDS = {
        "sequence",
        "event_type",
        "component",
        "before",
        "after"
    }

    def validate(self, event_history):
        """
        Validate the structure and consistency of event history.
        """

        if not isinstance(event_history, list):
            raise ValueError("Event history must be a list.")

        expected_sequence = 1

        for event in event_history:

            # Check event structure.
            if not isinstance(event, dict):
                raise ValueError("Each event must be a dictionary.")

            if not self.REQUIRED_FIELDS.issubset(event.keys()):
                raise ValueError("Event is missing required fields.")

            # Check sequence number.
            sequence = event["sequence"]

            if not isinstance(sequence, int) or isinstance(sequence, bool):
                raise ValueError("Sequence number must be an integer.")

            if sequence != expected_sequence:
                raise ValueError(
                    f"Invalid sequence number. Expected {expected_sequence}, "
                    f"received {sequence}."
                )

            expected_sequence += 1

            # Check event type.
            event_type = event["event_type"]

            if event_type not in self.VALID_EVENT_TYPES:
                raise ValueError(
                    f"Unknown event type: {event_type}"
                )

            # Check component.
            component = event["component"]

            if not isinstance(component, str) or not component:
                raise ValueError("Component must be a non-empty string.")

            # Check before and after fields.
            if "before" not in event or "after" not in event:
                raise ValueError("Event must contain before and after values.")

            # Validate event type against its component.
            if event_type == "PROGRAM_COUNTER_CHANGED":
                valid = component == "PC"

            elif event_type == "REGISTER_CHANGED":
                valid = component.startswith("R") and component[1:].isdigit()

            elif event_type == "MEMORY_CHANGED":
                valid = component.startswith("RAM[") and component.endswith("]")

            elif event_type == "INSTRUCTION_CHANGED":
                valid = component == "current_instruction"

            elif event_type == "CPU_RUNNING_STATUS_CHANGED":
                valid = component == "running"

            elif event_type == "CPU_HALTED_STATUS_CHANGED":
                valid = component == "halted"

            elif event_type == "EXECUTION_TRACE_CHANGED":
                valid = component == "execution_trace"

            else:
                valid = True

            if not valid:
                raise ValueError(
                    f"Event type {event_type} does not match "
                    f"component {component}."
                )

        return True
