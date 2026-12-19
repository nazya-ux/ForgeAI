
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.core.runtime import event_broker


router = APIRouter(
    tags=["Unified Event Communication"]
)


@router.websocket("/ws/events")
async def event_websocket(websocket: WebSocket):

    await websocket.accept()

    print("[ForgeAI] Unified Event WebSocket connected.")

    try:

        while True:

            message = await websocket.receive_json()

            action = message.get("action")
            event_name = message.get("event")

            if action == "SUBSCRIBE":

                if not isinstance(event_name, str) or not event_name.strip():

                    await websocket.send_json({
                        "type": "ERROR",
                        "message": "A valid event name is required."
                    })

                    continue

                await event_broker.subscribe(
                    event_name,
                    websocket
                )

                await websocket.send_json({
                    "type": "SUBSCRIBED",
                    "event": event_name,
                    "message": f"Subscribed to {event_name}."
                })

            elif action == "UNSUBSCRIBE":

                if not isinstance(event_name, str) or not event_name.strip():

                    await websocket.send_json({
                        "type": "ERROR",
                        "message": "A valid event name is required."
                    })

                    continue

                await event_broker.unsubscribe(
                    event_name,
                    websocket
                )

                await websocket.send_json({
                    "type": "UNSUBSCRIBED",
                    "event": event_name,
                    "message": f"Unsubscribed from {event_name}."
                })

            else:

                await websocket.send_json({
                    "type": "ERROR",
                    "message": "Unsupported event WebSocket action."
                })

    except WebSocketDisconnect:

        print("[ForgeAI] Unified Event WebSocket disconnected.")

    finally:

        await event_broker.disconnect(websocket)
