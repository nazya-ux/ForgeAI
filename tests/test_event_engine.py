
from engines.vision.src.event_engine import EventEngine


def test_event_delivery():

    print("Starting Event Engine test...")

    engine = EventEngine()
    received_events = []

    def listener(event):
        received_events.append(event)
        print("Listener received:", event)

    engine.subscribe("gesture.detected", listener)

    print("Emitting event...")

    engine.emit(
        "gesture.detected",
        {"gesture": "FIST"}
    )

    assert len(received_events) == 1
    assert received_events[0]["data"]["gesture"] == "FIST"

    print("PASS: Event delivered successfully!")


if __name__ == "__main__":
    test_event_delivery()
