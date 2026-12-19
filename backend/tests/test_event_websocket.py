
import threading

from fastapi.testclient import TestClient

from backend.main import app
from backend.core.runtime import event_broker


def main():

    print("\nStep 1: Starting FastAPI test client...")

    with TestClient(app) as client:

        print("Backend started.")

        print("\nStep 2: Connecting to Event WebSocket...")

        with client.websocket_connect("/ws/events") as websocket:

            print("WebSocket connected.")

            print("\nStep 3: Subscribing to gesture.detected...")

            websocket.send_json({
                "action": "SUBSCRIBE",
                "event": "gesture.detected"
            })

            response = websocket.receive_json()

            assert response["type"] == "SUBSCRIBED"

            print("Subscription successful.")

            print("\nStep 4: Publishing event from background thread...")

            event = {
                "event": "gesture.detected",
                "timestamp": "2026-12-18T12:00:00+00:00",
                "data": {
                    "gesture": "OPEN_PALM"
                }
            }

            thread = threading.Thread(
                target=event_broker.publish_from_thread,
                args=(event,)
            )

            thread.start()

            received = websocket.receive_json()

            thread.join(timeout=2)

            assert received["type"] == "EVENT"
            assert received["data"]["data"]["gesture"] == "OPEN_PALM"

            print("Event successfully delivered.")

            print("\nStep 5: Testing unsubscribe...")

            websocket.send_json({
                "action": "UNSUBSCRIBE",
                "event": "gesture.detected"
            })

            response = websocket.receive_json()

            assert response["type"] == "UNSUBSCRIBED"

            print("Unsubscribe successful.")

    print("\nStep 6: Checking subscriber cleanup...")

    subscriptions = __import__("asyncio").run(
        event_broker.get_subscriptions()
    )

    assert "gesture.detected" not in subscriptions

    print("Subscriber cleanup successful.")

    print("\nAll Event WebSocket tests passed!")


if __name__ == "__main__":
    main()
