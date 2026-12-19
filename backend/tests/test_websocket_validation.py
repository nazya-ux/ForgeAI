
import asyncio
import json
import urllib.request

import websockets


BASE_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000/ws/cpu"


def send_http_request(endpoint):

    request = urllib.request.Request(
        f"{BASE_URL}{endpoint}",
        method="POST"
    )

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))


async def test_websocket_validation():

    print("\n========== WEBSOCKET VALIDATION TEST ==========")

    # Start CPU.
    print("\nStep 1: Starting CPU...")

    send_http_request("/cpu/start")

    print("CPU started.")

    try:

        async with websockets.connect(WS_URL) as websocket:

            print("\nStep 2: Sending invalid CPU command...")

            await websocket.send(
                json.dumps({
                    "action": "COMMAND",
                    "command": "DESTROY_CPU"
                })
            )

            response = json.loads(await websocket.recv())

            assert response["type"] == "ERROR"
            assert "Invalid CPU command" in response["message"]

            print("Invalid command correctly rejected.")
            print("Error:", response["message"])

            # Verify that the connection remains active.
            print("\nStep 3: Testing connection after rejection...")

            await websocket.send(
                json.dumps({
                    "action": "GET_STATE"
                })
            )

            response = json.loads(await websocket.recv())

            assert response["type"] == "CPU_STATE"
            assert response["data"]["pc"] == 0

            print("WebSocket connection is still active.")
            print("CPU state retrieved successfully.")

        print("\nWebSocket validation tests passed.")

    finally:

        send_http_request("/cpu/stop")

        print("CPU stopped.")


asyncio.run(test_websocket_validation())
