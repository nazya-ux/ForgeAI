
import argparse
import json
import time

import cv2

from engines.vision.src.capture import FrameCapture
from engines.vision.src.hand_detector import HandDetector
from engines.vision.src.landmarks import LandmarkExtractor
from engines.vision.src.features import FeatureExtractor
from engines.vision.src.gesture_classifier import GestureClassifier
from engines.vision.src.event_engine import EventEngine

from engines.controller.command_controller import CommandController
from engines.controller.cpu_bridge import CPUBridge


def handle_gesture(
    event,
    command_controller,
    cpu_bridge,
    backend_mode
):
    """Handle detected gestures."""

    gesture = event["data"]["gesture"]

    if backend_mode:

        # Send a structured event to the backend.
        payload = {
            "event": "gesture.detected",
            "timestamp": event["timestamp"],
            "data": {
                "gesture": gesture
            }
        }

        print(
            "FORGEAI_EVENT:" + json.dumps(payload),
            flush=True
        )

        return

    # Standalone mode: control the CPU directly.
    print(f"\n[ForgeAI] Received gesture: {gesture}")

    command = command_controller.translate_gesture(gesture)

    if command is not None:

        print(f"[ForgeAI] CPU Command: {command}")

        state = cpu_bridge.send_command(command)

        print(
            f"[CPU] PC={state['pc']} | "
            f"R1={state['registers'][1]} | "
            f"R2={state['registers'][2]} | "
            f"RAM[100]={state['memory'][100]} | "
            f"Halted={state['halted']}"
        )

    else:
        print("[ForgeAI] No command mapped to this gesture.")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--backend",
        action="store_true",
        help="Run Vision Engine under backend management."
    )

    args = parser.parse_args()

    backend_mode = args.backend

    camera = FrameCapture()
    detector = HandDetector()

    landmark_extractor = LandmarkExtractor()
    feature_extractor = FeatureExtractor()
    classifier = GestureClassifier()

    event_engine = EventEngine()

    command_controller = CommandController()

    # Do not create a second CPU process in backend mode.
    cpu_bridge = None

    if not backend_mode:
        cpu_bridge = CPUBridge()

    event_engine.subscribe(
        "gesture.detected",
        lambda event: handle_gesture(
            event,
            command_controller,
            cpu_bridge,
            backend_mode
        )
    )

    previous_gesture = None

    tick_interval = 0.5
    last_tick = time.monotonic()

    try:

        camera.start()

        if backend_mode:

            print(
                "[ForgeAI] Vision Engine connected to backend.",
                flush=True
            )

        else:

            print("\n[ForgeAI] Vision-to-CPU integration active.")
            print("[ForgeAI] Press Q to exit.")

        while True:

            frame = camera.read_frame()

            results = detector.detect(frame)

            hands_data = landmark_extractor.extract(results)

            frame = detector.draw_landmarks(frame, results)

            if hands_data:

                hand_landmarks = hands_data[0]

                features = feature_extractor.extract(
                    hand_landmarks
                )

                gesture = classifier.classify(features)

                cv2.putText(
                    frame,
                    f"Gesture: {gesture}",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                if gesture != previous_gesture:

                    event_engine.emit(
                        "gesture.detected",
                        {"gesture": gesture}
                    )

                    previous_gesture = gesture

            else:

                previous_gesture = None

            # Automatic CPU ticking is only used in standalone mode.
            if cpu_bridge is not None:

                current_time = time.monotonic()

                if (
                    cpu_bridge.state["running"]
                    and not cpu_bridge.state["halted"]
                    and current_time - last_tick >= tick_interval
                ):

                    previous_pc = cpu_bridge.state["pc"]

                    state = cpu_bridge.send_command("TICK")

                    last_tick = current_time

                    if state["pc"] != previous_pc or state["halted"]:

                        print(
                            f"[CPU] PC={state['pc']} | "
                            f"R1={state['registers'][1]} | "
                            f"R2={state['registers'][2]} | "
                            f"RAM[100]={state['memory'][100]} | "
                            f"Halted={state['halted']}"
                        )

            cv2.imshow("ForgeAI Vision Engine", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except (RuntimeError, ValueError) as error:

        print(f"\n[ERROR] {error}", flush=True)

    finally:

        camera.release()
        detector.close()

        if cpu_bridge is not None:
            cpu_bridge.close()

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
