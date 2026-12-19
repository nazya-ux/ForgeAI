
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


async def test_websocket():

    print("\n========== CPU WEBSOCKET TEST ==========")

    # Start the CPU through the HTTP API.
    print("\nStep 1: Starting CPU...")

    start_result = send_http_request("/cpu/start")

    assert start_result["state"]["pc"] == 0

    print("CPU started successfully.")

    try:
        async with websockets.connect(WS_URL) as websocket:

            print("\nStep 2: Connecting WebSocket...")

            print("WebSocket connected.")

            # Request current CPU state.
            print("\nStep 3: Requesting CPU state...")

            await websocket.send(
                json.dumps({
                    "action": "GET_STATE"
                })
            )

            response = json.loads(await websocket.recv())

            assert response["type"] == "CPU_STATE"
            assert response["data"]["pc"] == 0

            print("CPU state received successfully.")
            print("Initial PC:", response["data"]["pc"])

            # Execute one CPU instruction.
            print("\nStep 4: Sending STEP command...")

            await websocket.send(
                json.dumps({
                    "action": "COMMAND",
                    "command": "STEP"
                })
            )

            response = json.loads(await websocket.recv())

            assert response["type"] == "CPU_STATE"
            assert response["data"]["pc"] == 1
            assert response["data"]["registers"][1] == 10

            print("CPU command executed successfully.")
            print("Updated PC:", response["data"]["pc"])
            print("Updated R1:", response["data"]["registers"][1])

            # Test unsupported action.
            print("\nStep 5: Testing invalid action...")

            await websocket.send(
                json.dumps({
                    "action": "INVALID_ACTION"
                })
            )

            response = json.loads(await websocket.recv())

            assert response["type"] == "ERROR"

            print("Invalid action correctly rejected.")

        print("\nWebSocket disconnected successfully.")

    finally:
        send_http_request("/cpu/stop")
        print("CPU stopped.")


asyncio.run(test_websocket())

print("\nCPU WEBSOCKET TESTS PASSED!")
