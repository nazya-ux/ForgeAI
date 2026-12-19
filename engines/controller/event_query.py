
class EventQuery:

    def __init__(self, event_history):
        self.event_history = event_history

    def get_events_by_type(self, event_type):

        matching_events = []

        for event in self.event_history:
            if event["event_type"] == event_type:
                matching_events.append(event)

        return matching_events

    def get_events_by_component(self, component):

        matching_events = []

        for event in self.event_history:
            if event["component"] == component:
                matching_events.append(event)

        return matching_events

    def get_events_by_sequence_range(self, start, end):

        matching_events = []

        for event in self.event_history:
            if start <= event["sequence"] <= end:
                matching_events.append(event)

        return matching_events

    def get_events_by_value(self, value):

        matching_events = []

        for event in self.event_history:
            if event["after"] == value:
                matching_events.append(event)

        return matching_events
    def search(self, event_type=None, component=None, value=None):

         matching_events = []

         for event in self.event_history:

            if event_type is not None:
                if event["event_type"] != event_type:
                    continue

            if component is not None:
                if event["component"] != component:
                    continue

            if value is not None:
                if event["after"] != value:
                    continue

            matching_events.append(event)
         return matching_events