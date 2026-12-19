
from datetime import datetime, timezone

from backend.events.event_broker import EventBroker
from backend.projects.project_manager import ProjectManager
from backend.experiments.experiment_manager import ExperimentManager
from backend.experiments.experiment_executor import ExperimentExecutor
from backend.services.cpu_service import CPUService
from backend.services.vision_service import VisionService

from engines.controller.command_controller import CommandController


# Central event distribution system.
event_broker = EventBroker()


def publish_event(event_name, source, data):

    event_broker.publish_from_thread({
        "event": event_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "data": data
    })


def publish_cpu_event(event_name, state):
    publish_event(event_name, "cpu", {"state": state})


# Shared services and managers.
cpu_service = CPUService(event_callback=publish_cpu_event)
project_manager = ProjectManager()
experiment_manager = ExperimentManager(project_manager=project_manager)
command_controller = CommandController()


def handle_vision_event(event):

    # Publish every received Vision event to subscribers.
    if not isinstance(event, dict):
        raise ValueError("Vision events must be dictionaries.")

    event.setdefault("source", "vision")
    event_broker.publish_from_thread(event)

    event_name = event.get("event")

    if event_name != "gesture.detected":
        return

    gesture = event.get("data", {}).get("gesture")

    if not gesture:
        return

    print(f"\n[ForgeAI Backend] Gesture received: {gesture}")

    command = command_controller.translate_gesture(gesture)

    if command is None:
        print("[ForgeAI Backend] No CPU command mapped.")
        return

    try:

        state = cpu_service.execute_command(command)

        print(
            f"[ForgeAI Backend] Command: {command} | "
            f"PC: {state['pc']} | "
            f"Halted: {state['halted']}"
        )

    except RuntimeError as error:

        print(
            f"[ForgeAI Backend] CPU command failed: {error}"
        )


# Shared Vision service.
vision_service = VisionService(
    event_callback=handle_vision_event
)

experiment_executor = ExperimentExecutor(
    experiment_manager=experiment_manager,
    cpu_service=cpu_service,
    vision_service=vision_service,
    event_callback=lambda event_name, data: publish_event(
        event_name, "experiment", data
    )
)
