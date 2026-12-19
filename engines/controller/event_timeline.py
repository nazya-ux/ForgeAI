
class EventTimeline:

    def __init__(self, event_history):

        # Preserve the original event history.
        self.event_history = event_history

    def get_first_event(self):

        if not self.event_history:
            return None

        return self.event_history[0]

    def get_last_event(self):

        if not self.event_history:
            return None

        return self.event_history[-1]

    def get_events_between(self, start, end):
        """
        Return events within an inclusive sequence range.
        """

        return [
            event
            for event in self.event_history
            if start <= event["sequence"] <= end
        ]

    def get_component_timeline(self, component):
        """
        Return the complete history of one CPU component.
        """

        return [
            event
            for event in self.event_history
            if event["component"] == component
        ]

    def get_event_count(self):

        return len(self.event_history)

    def get_unique_components(self):

        components = set()

        for event in self.event_history:
            components.add(event["component"])

        return sorted(components)

    def get_timeline_summary(self):
        """
        Return a summary of the recorded execution.
        """

        return {
            "total_events": self.get_event_count(),
            "first_event": self.get_first_event(),
            "last_event": self.get_last_event(),
            "unique_components": self.get_unique_components()
        }
