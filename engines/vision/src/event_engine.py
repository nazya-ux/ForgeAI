
from datetime import datetime, timezone


class EventEngine:

    def __init__(self):
        self.listeners = {}

    def subscribe(self, event_name, callback):
        """Register a function to receive an event."""

        if event_name not in self.listeners:
            self.listeners[event_name] = []

        self.listeners[event_name].append(callback)

    def emit(self, event_name, data=None):
        """Publish an event to all registered listeners."""

        event = {
            "event": event_name,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": data or {}
        }

        print(f"\n[ForgeAI Event] {event_name}")

        for callback in self.listeners.get(event_name, []):
            callback(event)

    def get_registered_events(self):
        """Return all event names with registered listeners."""

        return list(self.listeners.keys())
