
from backend.services.vision_service import VisionService


def main():

    vision = VisionService()

    print("\nStep 1: Starting Vision Engine...")

    result = vision.start()
    print(result)

    print("\nStep 2: Checking Vision Engine status...")

    status = vision.get_status()
    print(status)

    assert status["running"] is True

    print("\nStep 3: Stopping Vision Engine...")

    result = vision.stop()
    print(result)

    assert result["status"] == "stopped"

    print("\nVision Service test passed!")


if __name__ == "__main__":
    main()
