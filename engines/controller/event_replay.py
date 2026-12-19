
from copy import deepcopy


class EventReplay:

    def __init__(self, event_history, initial_snapshot):

        # Preserve the original event history.
        self.event_history = deepcopy(event_history)

        # Store the original CPU snapshot.
        self.initial_snapshot = deepcopy(initial_snapshot)

        # Current replay position.
        self.current_index = 0

        # Begin with the complete initial CPU state.
        self.reconstructed_state = deepcopy(initial_snapshot)

    def apply_event(self, event):
        """
        Apply one recorded event to the reconstructed CPU state.
        """

        component = event["component"]
        new_value = deepcopy(event["after"])

        # Update registers.
        if component.startswith("R") and component[1:].isdigit():

            register_index = int(component[1:])

            self.reconstructed_state["registers"][register_index] = new_value

        # Update memory.
        elif component.startswith("RAM[") and component.endswith("]"):

            address = int(component[4:-1])

            self.reconstructed_state["memory"][address] = new_value

        # Update program counter.
        elif component == "PC":

            self.reconstructed_state["pc"] = new_value

        # Update other CPU state fields.
        elif component in (
            "current_instruction",
            "running",
            "halted",
            "execution_trace"
        ):

            self.reconstructed_state[component] = new_value

    def replay_next(self):
        """
        Apply the next event in the recorded history.
        """

        if self.current_index >= len(self.event_history):
            return None

        event = self.event_history[self.current_index]

        self.apply_event(event)

        self.current_index += 1

        return event

    def replay_all(self):
        """
        Replay every remaining event.
        """

        replayed_events = []

        while self.current_index < len(self.event_history):

            event = self.replay_next()

            replayed_events.append(event)

        return replayed_events

    def reset(self):
        """
        Restore the initial CPU snapshot and reset replay position.
        """

        self.current_index = 0

        self.reconstructed_state = deepcopy(
            self.initial_snapshot
        )
