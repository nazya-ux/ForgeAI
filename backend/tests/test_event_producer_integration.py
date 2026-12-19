import asyncio
import io
import json
import socket
import tempfile
import threading
import time
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import uvicorn
import websockets

from backend.core import runtime
from backend.main import app
from backend.services.vision_service import VisionService


class EventProducerIntegrationTests(unittest.IsolatedAsyncioTestCase):

    @classmethod
    def setUpClass(cls):

        cls.storage_directory = tempfile.TemporaryDirectory(
            dir=Path(__file__).resolve().parent
        )
        cls.original_project_storage = runtime.project_manager.storage_path
        cls.original_experiment_storage = runtime.experiment_manager.storage_path
        runtime.project_manager.storage_path = (
            Path(cls.storage_directory.name) / "projects"
        )
        runtime.experiment_manager.storage_path = (
            Path(cls.storage_directory.name) / "experiments"
        )
        runtime.project_manager.storage_path.mkdir(parents=True)
        runtime.experiment_manager.storage_path.mkdir(parents=True)

        cls.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        cls.listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        cls.listener.bind(("127.0.0.1", 0))
        cls.listener.listen(5)
        cls.port = cls.listener.getsockname()[1]

        config = uvicorn.Config(
            app,
            host="127.0.0.1",
            port=cls.port,
            log_level="critical",
            lifespan="on"
        )
        cls.server = uvicorn.Server(config)
        cls.server_thread = threading.Thread(
            target=cls.server.run,
            kwargs={"sockets": [cls.listener]},
            daemon=True
        )
        cls.server_thread.start()

        if not cls.server.started:
            deadline = time.monotonic() + 10
            while (
                not cls.server.started
                and cls.server_thread.is_alive()
                and time.monotonic() < deadline
            ):
                time.sleep(0.02)

        if not cls.server.started:
            cls.server.should_exit = True
            cls.server_thread.join(timeout=5)
            raise RuntimeError("Uvicorn did not start for event integration tests.")

        cls.websocket_url = f"ws://127.0.0.1:{cls.port}/ws/events"
        cls.http_url = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):

        cls.server.should_exit = True
        cls.server_thread.join(timeout=10)
        if cls.server_thread.is_alive():
            raise RuntimeError("Uvicorn did not stop after event integration tests.")

        runtime.cpu_service.stop()
        runtime.vision_service.stop()
        runtime.project_manager.storage_path = cls.original_project_storage
        runtime.experiment_manager.storage_path = cls.original_experiment_storage
        cls.storage_directory.cleanup()

    async def subscribe(self, websocket, event_name):

        await websocket.send(json.dumps({
            "action": "SUBSCRIBE",
            "event": event_name
        }))
        response = json.loads(await asyncio.wait_for(websocket.recv(), 2))
        self.assertEqual(response["type"], "SUBSCRIBED")
        self.assertEqual(response["event"], event_name)

    async def unsubscribe(self, websocket, event_name):

        await websocket.send(json.dumps({
            "action": "UNSUBSCRIBE",
            "event": event_name
        }))
        response = json.loads(await asyncio.wait_for(websocket.recv(), 2))
        self.assertEqual(response["type"], "UNSUBSCRIBED")

    async def receive_event(self, websocket, event_name, source):

        message = json.loads(await asyncio.wait_for(websocket.recv(), 3))
        self.assertEqual(message["type"], "EVENT")
        event = message["data"]
        self.assertEqual(event["event"], event_name)
        self.assertEqual(event["source"], source)
        timestamp = datetime.fromisoformat(event["timestamp"])
        self.assertIsNotNone(timestamp.tzinfo)
        self.assertIsInstance(event["data"], dict)
        return event

    async def assert_no_message(self, websocket):

        with self.assertRaises(asyncio.TimeoutError):
            await asyncio.wait_for(websocket.recv(), 0.15)

    async def request(self, method, path, payload=None):

        def send_request():
            body = None if payload is None else json.dumps(payload).encode("utf-8")
            request = Request(
                self.http_url + path,
                data=body,
                method=method,
                headers={"Content-Type": "application/json"}
            )
            try:
                with urlopen(request, timeout=3) as response:
                    return response.status, json.loads(
                        response.read().decode("utf-8")
                    )
            except HTTPError as error:
                return error.code, json.loads(error.read().decode("utf-8"))

        return await asyncio.to_thread(send_request)

    async def get_subscriptions(self):

        loop = runtime.event_broker.loop
        future = asyncio.run_coroutine_threadsafe(
            runtime.event_broker.get_subscriptions(),
            loop
        )
        return await asyncio.to_thread(future.result, 2)

    async def wait_for_unsubscribe_cleanup(self, event_name):

        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            subscriptions = await self.get_subscriptions()
            if event_name not in subscriptions:
                return
            await asyncio.sleep(0.02)

        self.fail(f"Subscription {event_name!r} was not cleaned up.")

    async def test_real_cpu_service_events_reach_websocket_once(self):

        async with websockets.connect(self.websocket_url) as websocket:
            for event_name in (
                "cpu.started",
                "cpu.state_changed",
                "cpu.stopped"
            ):
                await self.subscribe(websocket, event_name)

            initial_state = runtime.cpu_service.start()
            started = await self.receive_event(
                websocket, "cpu.started", "cpu"
            )
            self.assertEqual(started["data"]["state"]["pc"], initial_state["pc"])

            state = runtime.cpu_service.execute_command("STEP")
            changed = await self.receive_event(
                websocket, "cpu.state_changed", "cpu"
            )
            self.assertEqual(changed["data"]["state"]["pc"], state["pc"])

            runtime.cpu_service.stop()
            stopped = await self.receive_event(
                websocket, "cpu.stopped", "cpu"
            )
            self.assertEqual(stopped["data"]["state"]["pc"], state["pc"])
            await self.assert_no_message(websocket)

    async def test_vision_callback_event_reaches_websocket_once(self):

        timestamp = datetime.now().astimezone().isoformat()
        event = {
            "event": "gesture.detected",
            "timestamp": timestamp,
            "data": {"gesture": "VICTORY"}
        }
        vision_service = VisionService(event_callback=runtime.handle_vision_event)
        vision_service.process = SimpleNamespace(
            stdout=io.StringIO(
                vision_service.EVENT_PREFIX + json.dumps(event) + "\n"
            )
        )

        async with websockets.connect(self.websocket_url) as websocket:
            await self.subscribe(websocket, "gesture.detected")

            await asyncio.to_thread(vision_service._read_output)

            event = await self.receive_event(
                websocket, "gesture.detected", "vision"
            )
            self.assertEqual(event["timestamp"], timestamp)
            self.assertEqual(event["data"], {"gesture": "VICTORY"})
            await self.assert_no_message(websocket)

    async def test_project_and_experiment_api_events_reach_websocket_once(self):

        event_names = (
            "project.created",
            "project.updated",
            "project.deleted",
            "experiment.created",
            "experiment.configuration_updated",
            "experiment.status_changed",
            "experiment.started",
            "experiment.completed",
            "experiment.failed",
            "experiment.deleted"
        )
        async with websockets.connect(self.websocket_url) as websocket:
            for event_name in event_names:
                await self.subscribe(websocket, event_name)

            status, project = await self.request(
                "POST",
                "/projects/",
                {"name": "Event integration project"}
            )
            self.assertEqual(status, 200)
            project_id = project["id"]
            created_project = await self.receive_event(
                websocket, "project.created", "project"
            )
            self.assertEqual(created_project["data"]["project_id"], project_id)

            status, updated_project = await self.request(
                "PUT",
                f"/projects/{project_id}",
                {"name": "Updated event project"}
            )
            self.assertEqual(status, 200)
            updated_event = await self.receive_event(
                websocket, "project.updated", "project"
            )
            self.assertEqual(updated_event["data"]["project_id"], project_id)

            status, experiment = await self.request(
                "POST",
                "/experiments/",
                {
                    "project_id": project_id,
                    "name": "Event integration experiment",
                    "configuration": {}
                }
            )
            self.assertEqual(status, 201)
            experiment_id = experiment["id"]
            created_experiment = await self.receive_event(
                websocket, "experiment.created", "experiment"
            )
            self.assertEqual(
                created_experiment["data"],
                {
                    "experiment_id": experiment_id,
                    "project_id": project_id
                }
            )

            status, _ = await self.request(
                "PUT",
                f"/experiments/{experiment_id}/configuration",
                {"configuration": {"engine": "vision", "operation": "status"}}
            )
            self.assertEqual(status, 200)
            configuration_event = await self.receive_event(
                websocket,
                "experiment.configuration_updated",
                "experiment"
            )
            self.assertEqual(
                configuration_event["data"]["experiment_id"],
                experiment_id
            )

            status, completed = await self.request(
                "POST",
                f"/experiments/{experiment_id}/run"
            )
            self.assertEqual(status, 200)
            self.assertEqual(completed["status"], "completed")
            started_event = await self.receive_event(
                websocket, "experiment.started", "experiment"
            )
            completed_event = await self.receive_event(
                websocket, "experiment.completed", "experiment"
            )
            self.assertEqual(
                started_event["data"],
                {
                    "experiment_id": experiment_id,
                    "project_id": project_id,
                    "status": "running"
                }
            )
            self.assertEqual(
                completed_event["data"],
                {
                    "experiment_id": experiment_id,
                    "project_id": project_id,
                    "status": "completed"
                }
            )

            status, _ = await self.request(
                "DELETE",
                f"/experiments/{experiment_id}"
            )
            self.assertEqual(status, 200)
            deleted_experiment = await self.receive_event(
                websocket, "experiment.deleted", "experiment"
            )
            self.assertEqual(
                deleted_experiment["data"]["experiment_id"],
                experiment_id
            )

            status, status_experiment = await self.request(
                "POST",
                "/experiments/",
                {
                    "project_id": project_id,
                    "name": "Status API event experiment",
                    "configuration": {}
                }
            )
            self.assertEqual(status, 201)
            status_experiment_id = status_experiment["id"]
            await self.receive_event(
                websocket, "experiment.created", "experiment"
            )

            status, running = await self.request(
                "PATCH",
                f"/experiments/{status_experiment_id}/status",
                {"status": "running"}
            )
            self.assertEqual(status, 200)
            running_event = await self.receive_event(
                websocket, "experiment.status_changed", "experiment"
            )
            self.assertEqual(running_event["data"]["status"], "running")

            status, cancelled = await self.request(
                "PATCH",
                f"/experiments/{status_experiment_id}/status",
                {"status": "cancelled"}
            )
            self.assertEqual(status, 200)
            cancelled_event = await self.receive_event(
                websocket, "experiment.status_changed", "experiment"
            )
            self.assertEqual(cancelled_event["data"]["status"], "cancelled")
            self.assertEqual(
                cancelled_event["data"]["experiment_id"],
                status_experiment_id
            )

            status, _ = await self.request(
                "DELETE",
                f"/experiments/{status_experiment_id}"
            )
            self.assertEqual(status, 200)
            await self.receive_event(
                websocket, "experiment.deleted", "experiment"
            )

            status, failed_experiment = await self.request(
                "POST",
                "/experiments/",
                {
                    "project_id": project_id,
                    "name": "Failure event experiment",
                    "configuration": {
                        "engine": "cpu",
                        "commands": ["UNSUPPORTED"]
                    }
                }
            )
            self.assertEqual(status, 201)
            failed_experiment_id = failed_experiment["id"]
            await self.receive_event(
                websocket, "experiment.created", "experiment"
            )

            status, failed = await self.request(
                "POST",
                f"/experiments/{failed_experiment_id}/run"
            )
            self.assertEqual(status, 200)
            self.assertEqual(failed["status"], "failed")
            await self.receive_event(
                websocket, "experiment.started", "experiment"
            )
            failed_event = await self.receive_event(
                websocket, "experiment.failed", "experiment"
            )
            self.assertEqual(
                failed_event["data"],
                {
                    "experiment_id": failed_experiment_id,
                    "project_id": project_id,
                    "status": "failed"
                }
            )

            status, _ = await self.request(
                "DELETE",
                f"/experiments/{failed_experiment_id}"
            )
            self.assertEqual(status, 200)
            await self.receive_event(
                websocket, "experiment.deleted", "experiment"
            )

            status, _ = await self.request(
                "DELETE",
                f"/projects/{project_id}"
            )
            self.assertEqual(status, 200)
            deleted_project = await self.receive_event(
                websocket, "project.deleted", "project"
            )
            self.assertEqual(deleted_project["data"]["project_id"], project_id)
            await self.assert_no_message(websocket)

    async def test_background_thread_unsubscribe_and_disconnect_cleanup(self):

        event_name = "integration.thread_probe"
        async with websockets.connect(self.websocket_url) as websocket:
            await self.subscribe(websocket, event_name)

            publisher = threading.Thread(
                target=runtime.event_broker.publish_from_thread,
                args=({
                    "event": event_name,
                    "source": "integration",
                    "data": {"threaded": True}
                },)
            )
            publisher.start()
            event = await self.receive_event(
                websocket, event_name, "integration"
            )
            publisher.join(timeout=2)
            self.assertFalse(publisher.is_alive())
            self.assertEqual(event["data"], {"threaded": True})

            await self.unsubscribe(websocket, event_name)
            runtime.event_broker.publish_from_thread({
                "event": event_name,
                "source": "integration",
                "data": {"should_not_arrive": True}
            })
            await self.assert_no_message(websocket)

        disconnected_event = "integration.disconnect_probe"
        websocket = await websockets.connect(self.websocket_url)
        await self.subscribe(websocket, disconnected_event)
        self.assertEqual(
            (await self.get_subscriptions())[disconnected_event],
            1
        )
        await websocket.close()
        await self.wait_for_unsubscribe_cleanup(disconnected_event)


if __name__ == "__main__":
    unittest.main()
