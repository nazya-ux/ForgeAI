import json
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from backend.core.runtime import cpu_service, experiment_manager, project_manager
from backend.main import app


async def asgi_request(method, target, payload=None):

    parsed_target = urlsplit(target)
    body = b"" if payload is None else json.dumps(payload).encode("utf-8")
    sent_body = False
    messages = []

    async def receive():
        nonlocal sent_body
        if not sent_body:
            sent_body = True
            return {
                "type": "http.request",
                "body": body,
                "more_body": False
            }
        return {"type": "http.disconnect"}

    async def send(message):
        messages.append(message)

    path = parsed_target.path
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": parsed_target.query.encode("ascii"),
        "root_path": "",
        "headers": [
            (b"host", b"testserver"),
            (b"content-type", b"application/json")
        ],
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8000)
    }

    await app(scope, receive, send)
    response_start = next(
        message for message in messages
        if message["type"] == "http.response.start"
    )
    response_body = next(
        message for message in messages
        if message["type"] == "http.response.body"
    )
    return response_start["status"], json.loads(response_body["body"] or b"null")


class ExperimentApiTests(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        root = Path(self.temporary_directory.name)
        self.original_project_storage_path = project_manager.storage_path
        self.original_experiment_storage_path = experiment_manager.storage_path
        project_manager.storage_path = root / "projects"
        experiment_manager.storage_path = root / "experiments"
        project_manager.storage_path.mkdir(parents=True)
        experiment_manager.storage_path.mkdir(parents=True)
        self.lifespan = app.router.lifespan_context(app)
        await self.lifespan.__aenter__()

    async def asyncTearDown(self):
        await self.lifespan.__aexit__(None, None, None)
        self.assertIsNone(cpu_service.cpu)
        project_manager.storage_path = self.original_project_storage_path
        experiment_manager.storage_path = self.original_experiment_storage_path
        self.temporary_directory.cleanup()

    async def create_project(self, name="API test project"):
        status_code, project = await asgi_request(
            "POST",
            "/projects/",
            {"name": name}
        )
        self.assertEqual(status_code, 200)
        return project

    async def test_project_validation_crud_execution_and_result_routes(self):

        status_code, missing = await asgi_request(
            "POST",
            "/experiments/",
            {
                "project_id": "missing-project",
                "name": "invalid",
                "configuration": {}
            }
        )
        self.assertEqual(status_code, 404)
        self.assertIn("does not exist", missing["detail"])

        project = await self.create_project()
        status_code, experiment = await asgi_request(
            "POST",
            "/experiments/",
            {
                "project_id": project["id"],
                "name": "CPU API experiment",
                "configuration": {}
            }
        )
        self.assertEqual(status_code, 201)
        experiment_id = experiment["id"]
        self.assertEqual(experiment["project_id"], project["id"])

        status_code, filtered = await asgi_request(
            "GET",
            f"/experiments/?project_id={project['id']}"
        )
        self.assertEqual(status_code, 200)
        self.assertEqual([item["id"] for item in filtered], [experiment_id])

        status_code, updated = await asgi_request(
            "PUT",
            f"/experiments/{experiment_id}/configuration",
            {"configuration": {"engine": "cpu", "commands": ["STEP"]}}
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(updated["configuration"]["commands"], ["STEP"])

        status_code, completed = await asgi_request(
            "POST",
            f"/experiments/{experiment_id}/run"
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(completed["status"], "completed")

        status_code, result = await asgi_request(
            "GET",
            f"/experiments/{experiment_id}/results"
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(result["result"]["commands"], ["STEP"])

        status_code, deleted = await asgi_request(
            "DELETE",
            f"/experiments/{experiment_id}"
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(deleted["experiment_id"], experiment_id)

        status_code, missing_experiment = await asgi_request(
            "GET",
            f"/experiments/{experiment_id}"
        )
        self.assertEqual(status_code, 404)
        self.assertEqual(missing_experiment["detail"], "Experiment not found.")

    async def test_invalid_status_input_and_invalid_configuration(self):

        project = await self.create_project("Invalid input project")
        _, experiment = await asgi_request(
            "POST",
            "/experiments/",
            {
                "project_id": project["id"],
                "name": "invalid config",
                "configuration": {"engine": "cpu", "commands": ["INVALID"]}
            }
        )

        status_code, invalid_status = await asgi_request(
            "PATCH",
            f"/experiments/{experiment['id']}/status",
            {"status": "unknown"}
        )
        self.assertEqual(status_code, 422)

        status_code, failed = await asgi_request(
            "POST",
            f"/experiments/{experiment['id']}/run"
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(failed["status"], "failed")
        self.assertIn("supported commands", failed["error"])

        status_code, not_found = await asgi_request(
            "GET",
            "/experiments/?project_id=missing-project"
        )
        self.assertEqual(status_code, 404)

        vision = await self.create_project("Vision API project")
        status_code, vision_experiment = await asgi_request(
            "POST",
            "/experiments/",
            {
                "project_id": vision["id"],
                "name": "Vision status check",
                "configuration": {
                    "engine": "vision",
                    "operation": "status"
                }
            }
        )
        self.assertEqual(status_code, 201)
        status_code, vision_result = await asgi_request(
            "POST",
            f"/experiments/{vision_experiment['id']}/run"
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(vision_result["status"], "completed")
        self.assertEqual(
            vision_result["result"]["service"]["running"],
            False
        )

    async def test_project_deletion_is_rejected_when_experiments_exist(self):

        project = await self.create_project("Protected project")
        status_code, _ = await asgi_request(
            "POST",
            "/experiments/",
            {
                "project_id": project["id"],
                "name": "Project-bound experiment",
                "configuration": {}
            }
        )
        self.assertEqual(status_code, 201)

        status_code, response = await asgi_request(
            "DELETE",
            f"/projects/{project['id']}"
        )
        self.assertEqual(status_code, 409)
        self.assertIn("has experiments", response["detail"])

    async def test_project_retrieval_update_listing_and_empty_delete(self):

        project = await self.create_project("Mutable project")
        status_code, retrieved = await asgi_request(
            "GET",
            f"/projects/{project['id']}"
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(retrieved["name"], "Mutable project")

        status_code, updated = await asgi_request(
            "PUT",
            f"/projects/{project['id']}",
            {"name": "Updated project", "description": "edited"}
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(updated["name"], "Updated project")

        status_code, projects = await asgi_request("GET", "/projects/")
        self.assertEqual(status_code, 200)
        self.assertTrue(any(item["id"] == project["id"] for item in projects))

        status_code, deleted = await asgi_request(
            "DELETE",
            f"/projects/{project['id']}"
        )
        self.assertEqual(status_code, 200)
        self.assertEqual(deleted["project_id"], project["id"])


if __name__ == "__main__":
    unittest.main()
