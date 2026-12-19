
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


async def test_cpu_streaming():

    print("\n========== CPU STREAMING TEST ==========")

    print("\nStep 1: Starting CPU...")

    send_http_request("/cpu/start")

    print("CPU started.")

    try:

        async with websockets.connect(WS_URL) as websocket:

            print("\nStep 2: Subscribing to CPU updates...")

            await websocket.send(
                json.dumps({
                    "action": "SUBSCRIBE"
                })
            )

            response = json.loads(await websocket.recv())

            assert response["type"] == "SUBSCRIBED"

            print("Subscription successful.")

            print("\nStep 3: Receiving automatic CPU snapshots...")

            snapshots = []

            # Collect three automatically delivered snapshots.
            for index in range(3):

                response = json.loads(
                    await asyncio.wait_for(
                        websocket.recv(),
                        timeout=3
                    )
                )

                assert response["type"] == "CPU_STATE"

                snapshots.append(response["data"])

                print(
                    f"Snapshot {index + 1}: "
                    f"PC = {response['data']['pc']}"
                )

            assert len(snapshots) == 3

            print("\nStep 4: Unsubscribing...")

            await websocket.send(
                json.dumps({
                    "action": "UNSUBSCRIBE"
                })
            )

            response = json.loads(await websocket.recv())

            assert response["type"] == "UNSUBSCRIBED"

            print("Unsubscription successful.")

        print("\nCPU streaming tests passed.")

    finally:

        send_http_request("/cpu/stop")

        print("CPU stopped.")


asyncio.run(test_cpu_streaming())
