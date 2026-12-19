
class StateEventEngine:

    def __init__(self):
        self.events = []

    def generate_events(self, changes):
        """
        Convert detected CPU state changes into structured events.
        """

        generated_events = []

        for change in changes:

            component = change["component"]

            if component == "PC":
                event_type = "PROGRAM_COUNTER_CHANGED"

            elif component.startswith("RAM"):
                event_type = "MEMORY_CHANGED"

            elif component.startswith("R") and component[1:].isdigit():
                event_type = "REGISTER_CHANGED"

            elif component == "current_instruction":
                event_type = "INSTRUCTION_CHANGED"

            elif component == "running":
                event_type = "CPU_RUNNING_STATUS_CHANGED"

            elif component == "halted":
                event_type = "CPU_HALTED_STATUS_CHANGED"

            elif component == "execution_trace":
                event_type = "EXECUTION_TRACE_CHANGED"

            else:
                event_type = "UNKNOWN_STATE_CHANGE"

            event = {
                "event_type": event_type,
                "component": component,
                "before": change["before"],
                "after": change["after"]
            }

            generated_events.append(event)

        self.events.extend(generated_events)

        return generated_events
