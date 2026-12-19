from engines.controller.state_inspector import StateInspector
from engines.controller.state_event_engine import StateEventEngine
from engines.controller.event_logger import EventLogger


class StateMonitor:

    def __init__(self):

        self.inspector = StateInspector()
        self.event_engine = StateEventEngine()
        self.logger = EventLogger()

    def monitor(self, snapshot):

        # Detect CPU state changes.
        changes = self.inspector.inspect(snapshot)

        # Convert changes into structured events.
        events = self.event_engine.generate_events(changes)

        # Store events in chronological order.
        logged_events = self.logger.log_events(events)

        return logged_events