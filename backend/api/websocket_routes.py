
import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.core.runtime import cpu_service


router = APIRouter(
    tags=["Real-Time Communication"]
)


VALID_COMMANDS = {
    "RESUME",
    "PAUSE",
    "STEP",
    "TICK"
}


@router.websocket("/ws/cpu")
async def cpu_websocket(websocket: WebSocket):

    await websocket.accept()

    print("[ForgeAI] CPU WebSocket connected.")

    streaming = False

    try:

        while True:

            # Wait for the next client message.
            try:

                message = await asyncio.wait_for(
                    websocket.receive_json(),
                    timeout=0.5 if streaming else None
                )

            except asyncio.TimeoutError:

                # Send periodic CPU snapshots while subscribed.
                try:

                    state = cpu_service.get_state()

                    await websocket.send_json({
                        "type": "CPU_STATE",
                        "data": state
                    })

                except RuntimeError as error:

                    await websocket.send_json({
                        "type": "ERROR",
                        "message": str(error)
                    })

                continue

            action = message.get("action")

            # Request a single CPU snapshot.
            if action == "GET_STATE":

                try:

                    state = cpu_service.get_state()

                    await websocket.send_json({
                        "type": "CPU_STATE",
                        "data": state
                    })

                except RuntimeError as error:

                    await websocket.send_json({
                        "type": "ERROR",
                        "message": str(error)
                    })

            # Start automatic state streaming.
            elif action == "SUBSCRIBE":

                streaming = True

                await websocket.send_json({
                    "type": "SUBSCRIBED",
                    "message": "Automatic CPU state streaming enabled."
                })

            # Stop automatic state streaming.
            elif action == "UNSUBSCRIBE":

                streaming = False

                await websocket.send_json({
                    "type": "UNSUBSCRIBED",
                    "message": "Automatic CPU state streaming disabled."
                })

            # Execute a CPU command.
            elif action == "COMMAND":

                command = message.get("command")

                if command not in VALID_COMMANDS:

                    await websocket.send_json({
                        "type": "ERROR",
                        "message": f"Invalid CPU command: {command}"
                    })

                    continue

                try:

                    cpu_service.execute_command(command)

                    state = cpu_service.get_state()

                    await websocket.send_json({
                        "type": "CPU_STATE",
                        "data": state
                    })

                except RuntimeError as error:

                    await websocket.send_json({
                        "type": "ERROR",
                        "message": str(error)
                    })

            else:

                await websocket.send_json({
                    "type": "ERROR",
                    "message": "Unsupported WebSocket action."
                })

    except WebSocketDisconnect:

        print("[ForgeAI] CPU WebSocket disconnected.")
