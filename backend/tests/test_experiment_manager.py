import tempfile
import unittest

from pathlib import Path

from backend.experiments.experiment_manager import ExperimentManager
from backend.projects.project_manager import ProjectManager


class ExperimentManagerTests(unittest.TestCase):

    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.storage_path = Path(self.temporary_directory.name)
        self.project_manager = ProjectManager(
            storage_path=self.storage_path / "projects"
        )
        self.experiment_manager = ExperimentManager(
            storage_path=self.storage_path / "experiments",
            project_manager=self.project_manager
        )

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_creation_rejects_nonexistent_project(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            self.experiment_manager.create_experiment(
                project_id="missing-project",
                name="Invalid experiment"
            )

    def test_creation_persists_existing_project_id(self):
        project = self.project_manager.create_project("Valid project")

        experiment = self.experiment_manager.create_experiment(
            project_id=project["id"],
            name="Valid experiment"
        )

        stored = self.experiment_manager.get_experiment(experiment["id"])
        self.assertEqual(stored["project_id"], project["id"])

    def test_configuration_updates_only_before_execution(self):
        project = self.project_manager.create_project("Config project")
        experiment = self.experiment_manager.create_experiment(
            project["id"], "Config experiment"
        )

        updated = self.experiment_manager.update_configuration(
            experiment["id"], {"commands": ["STEP"]}
        )
        self.assertEqual(updated["configuration"], {"commands": ["STEP"]})
        self.experiment_manager.update_status(experiment["id"], "running")

        with self.assertRaisesRegex(ValueError, "before execution"):
            self.experiment_manager.update_configuration(
                experiment["id"], {"commands": ["TICK"]}
            )

    def test_status_transitions_and_result_retrieval(self):
        project = self.project_manager.create_project("Lifecycle project")
        experiment = self.experiment_manager.create_experiment(
            project["id"], "Lifecycle experiment"
        )

        running = self.experiment_manager.update_status(
            experiment["id"], "running"
        )
        result = {"states": [{"pc": 1}]}
        completed = self.experiment_manager.save_result(
            experiment["id"], result
        )

        self.assertIsNotNone(running["started_at"])
        self.assertEqual(self.experiment_manager.get_results(experiment["id"]), result)
        self.assertIsNotNone(completed["completed_at"])
        with self.assertRaisesRegex(ValueError, "Cannot transition"):
            self.experiment_manager.update_status(experiment["id"], "running")

    def test_project_filter_and_missing_experiment_results(self):
        project_a = self.project_manager.create_project("Project A")
        project_b = self.project_manager.create_project("Project B")
        experiment = self.experiment_manager.create_experiment(
            project_a["id"], "Experiment A"
        )
        self.experiment_manager.create_experiment(
            project_b["id"], "Experiment B"
        )

        self.assertEqual(
            [item["id"] for item in self.experiment_manager.list_experiments(
                project_a["id"]
            )],
            [experiment["id"]]
        )
        self.assertIsNone(self.experiment_manager.get_results("missing"))


def main():

    with tempfile.TemporaryDirectory() as temp_dir:

        manager = ExperimentManager(
            storage_path=Path(temp_dir)
        )

        print("\nStep 1: Creating an experiment...")

        experiment = manager.create_experiment(
            project_id="project-001",
            name="Vision Gesture Experiment",
            configuration={
                "engine": "vision",
                "model": "mediapipe",
                "confidence_threshold": 0.8
            }
        )

        experiment_id = experiment["id"]

        assert experiment["status"] == "created"
        assert experiment["configuration"]["engine"] == "vision"

        print("Experiment created successfully.")

        print("\nStep 2: Retrieving the experiment...")

        retrieved = manager.get_experiment(experiment_id)

        assert retrieved["id"] == experiment_id

        print("Experiment retrieved successfully.")

        print("\nStep 3: Listing experiments...")

        experiments = manager.list_experiments(
            project_id="project-001"
        )

        assert len(experiments) == 1

        print("Experiment listing successful.")

        print("\nStep 4: Updating experiment status...")

        updated = manager.update_status(
            experiment_id,
            "running"
        )

        assert updated["status"] == "running"
        assert updated["started_at"] is not None

        print("Experiment status updated.")

        print("\nStep 5: Saving experiment results...")

        result = {
            "accuracy": 0.95,
            "total_frames": 100,
            "detected_gestures": 95
        }

        completed = manager.save_result(
            experiment_id,
            result
        )

        assert completed["status"] == "completed"
        assert completed["result"]["accuracy"] == 0.95
        assert completed["completed_at"] is not None

        print("Experiment results saved.")

        print("\nStep 6: Testing persistence...")

        reloaded = manager.get_experiment(experiment_id)

        assert reloaded["status"] == "completed"
        assert reloaded["result"] == result

        print("Persistence verified.")

        print("\nStep 7: Testing failed experiment...")

        failed = manager.create_experiment(
            project_id="project-001",
            name="Failure Test"
        )

        failure = manager.save_error(
            failed["id"],
            "Simulated execution error."
        )

        assert failure["status"] == "failed"
        assert failure["error"] == "Simulated execution error."

        print("Failure tracking successful.")

        print("\nStep 8: Testing deletion...")

        deleted = manager.delete_experiment(experiment_id)

        assert deleted is True
        assert manager.get_experiment(experiment_id) is None

        print("Experiment deleted successfully.")

        print("\nAll Experiment Manager tests passed!")


if __name__ == "__main__":
    main()