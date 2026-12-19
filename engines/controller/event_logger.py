class EventLogger:

    def __init__(self):

        self.event_history = []
        self.event_counter = 0

    def log_events(self, events):

        logged_events = []

        for event in events:

            self.event_counter += 1

            log_entry = {
                "sequence": self.event_counter,
                "event_type": event["event_type"],
                "component": event["component"],
                "before": event["before"],
                "after": event["after"]
            }

            self.event_history.append(log_entry)

            logged_events.append(log_entry)

        return logged_events