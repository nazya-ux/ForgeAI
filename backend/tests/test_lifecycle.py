
import json
import urllib.request


BASE_URL = "http://127.0.0.1:8000"


def send_request(endpoint, method="GET"):

    request = urllib.request.Request(
        f"{BASE_URL}{endpoint}",
        method=method
    )

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))


def test_backend_lifecycle():

    print("\n========== BACKEND LIFECYCLE TEST ==========")

    # Start the CPU through the backend.
    print("\nStep 1: Starting CPU...")

    result = send_request("/cpu/start", "POST")

    assert result["state"]["pc"] == 0

    print("CPU started successfully.")

    # Verify that the CPU is active.
    print("\nStep 2: Checking CPU state...")

    state = send_request("/cpu/state")

    assert state["pc"] == 0

    print("CPU is active.")
    print("PC:", state["pc"])

    print("\nStep 3: Shutdown preparation complete.")

    print("Now stop the backend using Ctrl+C in Terminal 1.")
    print("Check whether the lifespan cleanup stops the CPU.")


if __name__ == "__main__":
    test_backend_lifecycle()
