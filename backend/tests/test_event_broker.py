
import asyncio
import threading
import unittest

from backend.events.event_broker import EventBroker


class MockWebSocket:

    def __init__(self):
        self.messages = []

    async def send_json(self, message):
        self.messages.append(message)


class EventBrokerTests(unittest.IsolatedAsyncioTestCase):

    async def test_publish_normalizes_event_and_cleans_failed_subscriber(self):

        class DisconnectedWebSocket:
            async def send_json(self, message):
                raise RuntimeError("disconnected")

        broker = EventBroker()
        client = MockWebSocket()
        disconnected = DisconnectedWebSocket()
        await broker.subscribe("cpu.state_changed", client)
        await broker.subscribe("cpu.state_changed", disconnected)

        await broker.publish({
            "event": "cpu.state_changed",
            "source": "cpu",
            "data": {"pc": 4}
        })

        delivered = client.messages[0]["data"]
        self.assertEqual(delivered["source"], "cpu")
        self.assertEqual(delivered["data"], {"pc": 4})
        self.assertTrue(delivered["timestamp"])
        self.assertEqual(
            await broker.get_subscriptions(),
            {"cpu.state_changed": 1}
        )

    async def test_publish_rejects_non_object_event_payload(self):
        broker = EventBroker()
        with self.assertRaisesRegex(ValueError, "dictionary"):
            await broker.publish([])

    async def test_publish_from_worker_thread_delivers_event(self):
        broker = EventBroker()
        received = asyncio.Event()

        class WaitingWebSocket:
            async def send_json(self, message):
                self.message = message
                received.set()

        websocket = WaitingWebSocket()
        broker.set_loop(asyncio.get_running_loop())
        await broker.subscribe("vision.updated", websocket)
        worker = threading.Thread(
            target=broker.publish_from_thread,
            args=({
                "event": "vision.updated",
                "source": "vision",
                "data": {"active": True}
            },)
        )
        worker.start()
        await asyncio.wait_for(received.wait(), timeout=1)
        worker.join(timeout=1)

        self.assertFalse(worker.is_alive())
        self.assertEqual(
            websocket.message["data"]["data"],
            {"active": True}
        )
        await broker.disconnect(websocket)
        self.assertEqual(await broker.get_subscriptions(), {})


async def main():

    broker = EventBroker()

    client_a = MockWebSocket()
    client_b = MockWebSocket()
    client_c = MockWebSocket()

    print("\nStep 1: Registering subscribers...")

    await broker.subscribe("gesture.detected", client_a)
    await broker.subscribe("gesture.detected", client_b)
    await broker.subscribe("cpu.state_changed", client_c)

    print(await broker.get_subscriptions())

    print("\nStep 2: Publishing a gesture event...")

    event = {
        "event": "gesture.detected",
        "data": {
            "gesture": "OPEN_PALM"
        }
    }

    await broker.publish(event)

    assert len(client_a.messages) == 1
    assert len(client_b.messages) == 1
    assert len(client_c.messages) == 0

    print("Event delivered to correct subscribers.")

    print("\nStep 3: Testing unsubscribe...")

    await broker.unsubscribe("gesture.detected", client_a)

    await broker.publish(event)

    assert len(client_a.messages) == 1
    assert len(client_b.messages) == 2

    print("Unsubscribe successful.")

    print("\nStep 4: Testing disconnect cleanup...")

    await broker.disconnect(client_b)

    subscriptions = await broker.get_subscriptions()

    assert "gesture.detected" not in subscriptions
    assert subscriptions["cpu.state_changed"] == 1

    print("Disconnected client removed.")

    print("\nStep 5: Testing invalid event...")

    try:
        await broker.publish({"data": {}})
        raise AssertionError("Invalid event was accepted.")

    except ValueError:
        print("Invalid event correctly rejected.")

    print("\nAll Event Broker tests passed!")


if __name__ == "__main__":
    asyncio.run(main())
