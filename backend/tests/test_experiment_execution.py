import tempfile
import threading
import unittest
from pathlib import Path

from backend.experiments.experiment_executor import ExperimentExecutor
from backend.experiments.experiment_manager import ExperimentManager
from backend.projects.project_manager import ProjectManager
from backend.services.cpu_service import CPUService
from backend.services.vision_service import VisionService


class ExperimentExecutionTests(unittest.TestCase):

    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        root = Path(self.temporary_directory.name)
        self.projects = ProjectManager(root / "projects")
        self.experiments = ExperimentManager(
            root / "experiments",
            project_manager=self.projects
        )
        self.project = self.projects.create_project("Execution project")
        self.cpu = CPUService()
        self.events = []

    def tearDown(self):
        self.cpu.stop()
        self.temporary_directory.cleanup()

    def make_executor(self, vision_service=None):
        return ExperimentExecutor(
            experiment_manager=self.experiments,
            cpu_service=self.cpu,
            vision_service=vision_service or VisionService(),
            event_callback=lambda name, data: self.events.append((name, data))
        )

    def create_experiment(self, configuration):
        return self.experiments.create_experiment(
            self.project["id"],
            "Execution test",
            configuration
        )

    def test_cpu_execution_runs_supported_commands_and_stores_result(self):
        experiment = self.create_experiment({
            "engine": "cpu",
            "commands": ["STEP", "STEP"]
        })

        completed = self.make_executor().execute(experiment["id"])

        self.assertEqual(completed["status"], "completed")
        self.assertEqual(completed["result"]["commands"], ["STEP", "STEP"])
        self.assertEqual(
            [state["pc"] for state in completed["result"]["states"]],
            [0, 1, 2]
        )
        self.assertEqual(
            [event for event, _ in self.events],
            ["experiment.started", "experiment.completed"]
        )

    def test_invalid_configuration_is_recorded_as_failure(self):
        experiment = self.create_experiment({
            "engine": "cpu",
            "commands": ["RESET"]
        })

        failed = self.make_executor().execute(experiment["id"])

        self.assertEqual(failed["status"], "failed")
        self.assertIn("supported commands", failed["error"])
        self.assertIsNotNone(failed["started_at"])
        self.assertIsNotNone(failed["completed_at"])

    def test_vision_execution_uses_supported_service_operation(self):

        class VisionServiceStub:
            def __init__(self):
                self.calls = []

            def start(self):
                self.calls.append("start")
                return {"status": "started", "pid": 42}

            def get_status(self):
                self.calls.append("status")
                return {"running": False}

            def stop(self):
                self.calls.append("stop")
                return {"status": "stopped"}

        vision = VisionServiceStub()
        executor = self.make_executor(vision)
        for operation in ("start", "status", "stop"):
            experiment = self.create_experiment({
                "engine": "vision",
                "operation": operation
            })
            completed = executor.execute(experiment["id"])
            self.assertEqual(completed["status"], "completed")
            self.assertEqual(completed["result"]["operation"], operation)

        self.assertEqual(vision.calls, ["start", "status", "stop"])

    def test_conflicting_execution_is_rejected(self):
        started = threading.Event()
        finish = threading.Event()

        class BlockingCPUService:
            def execute_commands(self, commands):
                started.set()
                if not finish.wait(timeout=2):
                    raise TimeoutError("Test execution timed out.")
                return [{"pc": 0}, {"pc": 1}]

        executor = ExperimentExecutor(
            experiment_manager=self.experiments,
            cpu_service=BlockingCPUService(),
            vision_service=VisionService()
        )
        first = self.create_experiment({
            "engine": "cpu",
            "commands": ["STEP"]
        })
        second = self.create_experiment({
            "engine": "cpu",
            "commands": ["STEP"]
        })
        outcome = []
        worker = threading.Thread(
            target=lambda: outcome.append(executor.execute(first["id"]))
        )
        worker.start()

        self.assertTrue(started.wait(timeout=2))
        with self.assertRaisesRegex(RuntimeError, "currently executing"):
            executor.execute(second["id"])

        finish.set()
        worker.join(timeout=2)
        self.assertFalse(worker.is_alive())
        self.assertEqual(outcome[0]["status"], "completed")
