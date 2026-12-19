
import asyncio
from collections import defaultdict
from datetime import datetime, timezone
import threading


class EventBroker:

    def __init__(self):

        self.subscribers = defaultdict(set)

        self.lock = asyncio.Lock()

        # FastAPI's event loop will be registered at startup.
        self.loop = None
        self.loop_thread_id = None

    def set_loop(self, loop):

        self.loop = loop
        self.loop_thread_id = (
            threading.get_ident()
            if loop is not None
            else None
        )

    @staticmethod
    def normalize_event(event):

        if not isinstance(event, dict):
            raise ValueError("Event must be a dictionary.")

        event_name = event.get("event")
        if not isinstance(event_name, str) or not event_name.strip():
            raise ValueError("Event must contain a valid event name.")
        event_name = event_name.strip()

        data = event.get("data", {})
        if not isinstance(data, dict):
            raise ValueError("Event data must be a dictionary.")

        timestamp = event.get("timestamp")
        if not isinstance(timestamp, str) or not timestamp:
            timestamp = datetime.now(timezone.utc).isoformat()

        source = event.get("source")
        if not isinstance(source, str) or not source.strip():
            source = "unknown"

        return {
            "event": event_name,
            "timestamp": timestamp,
            "source": source,
            "data": data
        }

    async def subscribe(self, event_name, websocket):

        if not isinstance(event_name, str) or not event_name.strip():
            raise ValueError("A valid event name is required.")

        event_name = event_name.strip()
        async with self.lock:

            self.subscribers[event_name].add(websocket)

    async def unsubscribe(self, event_name, websocket):

        if not isinstance(event_name, str) or not event_name.strip():
            return

        event_name = event_name.strip()
        async with self.lock:

            self.subscribers[event_name].discard(websocket)

            if not self.subscribers[event_name]:
                del self.subscribers[event_name]

    async def publish(self, event):

        normalized_event = self.normalize_event(event)
        event_name = normalized_event["event"]

        async with self.lock:

            recipients = list(
                self.subscribers.get(event_name, set())
            )

        failed_connections = []

        for websocket in recipients:

            try:

                await websocket.send_json({
                    "type": "EVENT",
                    "data": normalized_event
                })

            except Exception:

                failed_connections.append(websocket)

        for websocket in failed_connections:

            await self.unsubscribe(
                event_name,
                websocket
            )

    def publish_from_thread(self, event):

        if self.loop is None or self.loop.is_closed():

            print(
                "[ForgeAI EventBroker] Event loop unavailable."
            )

            return

        coroutine = self.publish(event)
        try:
            if threading.get_ident() == self.loop_thread_id:
                task = self.loop.create_task(coroutine)
                task.add_done_callback(self._report_result)
                return

            future = asyncio.run_coroutine_threadsafe(coroutine, self.loop)
        except RuntimeError as error:
            coroutine.close()
            print(f"[ForgeAI EventBroker] Publish scheduling error: {error}")
            return

        future.add_done_callback(self._report_result)

    @staticmethod
    def _report_result(result):

        try:
            result.result()
        except Exception as error:
            print(f"[ForgeAI EventBroker] Publish error: {error}")

    async def disconnect(self, websocket):

        async with self.lock:

            empty_events = []

            for event_name, connections in self.subscribers.items():

                connections.discard(websocket)

                if not connections:
                    empty_events.append(event_name)

            for event_name in empty_events:
                del self.subscribers[event_name]

    async def get_subscriptions(self):

        async with self.lock:

            return {
                event_name: len(connections)
                for event_name, connections in self.subscribers.items()
            }
