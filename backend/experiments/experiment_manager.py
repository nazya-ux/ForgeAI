
import json

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


class ExperimentManager:

    VALID_STATUSES = {
        "created",
        "running",
        "completed",
        "failed",
        "cancelled"
    }

    def __init__(self, storage_path=None, project_manager=None):

        if storage_path is None:
            storage_path = (
                Path(__file__).resolve().parent / "data"
            )

        self.storage_path = Path(storage_path)

        self.storage_path.mkdir(
            parents=True,
            exist_ok=True
        )

        self.project_manager = project_manager

    def create_experiment(
        self,
        project_id,
        name,
        configuration=None
    ):

        if not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("A valid project ID is required.")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Experiment name cannot be empty.")

        if self.project_manager is not None:

            project = self.project_manager.get_project(project_id)

            if project is None:
                raise ValueError("The specified project does not exist.")

        if configuration is None:
            configuration = {}

        if not isinstance(configuration, dict):
            raise ValueError("Configuration must be a dictionary.")

        experiment_id = str(uuid4())

        now = datetime.now(timezone.utc).isoformat()

        experiment = {
            "id": experiment_id,
            "project_id": project_id,
            "name": name.strip(),
            "configuration": configuration,
            "status": "created",
            "created_at": now,
            "updated_at": now,
            "started_at": None,
            "completed_at": None,
            "result": None,
            "error": None
        }

        self._save_experiment(experiment)

        return experiment

    def get_experiment(self, experiment_id):

        file_path = self._get_experiment_path(experiment_id)

        if not file_path.exists():
            return None

        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def list_experiments(self, project_id=None):

        experiments = []

        for file_path in self.storage_path.glob("*.json"):

            with file_path.open("r", encoding="utf-8") as file:
                experiment = json.load(file)

            if (
                project_id is None
                or experiment["project_id"] == project_id
            ):
                experiments.append(experiment)

        return sorted(
            experiments,
            key=lambda experiment: experiment["created_at"],
            reverse=True
        )

    def update_status(self, experiment_id, status):

        if status not in self.VALID_STATUSES:
            raise ValueError("Invalid experiment status.")

        experiment = self.get_experiment(experiment_id)

        if experiment is None:
            return None

        experiment["status"] = status

        now = datetime.now(timezone.utc).isoformat()

        if status == "running":
            experiment["started_at"] = now

        if status in {"completed", "failed", "cancelled"}:
            experiment["completed_at"] = now

        experiment["updated_at"] = now

        self._save_experiment(experiment)

        return experiment

    def save_result(self, experiment_id, result):

        experiment = self.get_experiment(experiment_id)

        if experiment is None:
            return None

        if not isinstance(result, dict):
            raise ValueError("Experiment result must be a dictionary.")

        experiment["result"] = result
        experiment["status"] = "completed"

        now = datetime.now(timezone.utc).isoformat()

        experiment["completed_at"] = now
        experiment["updated_at"] = now

        self._save_experiment(experiment)

        return experiment

    def save_error(self, experiment_id, error):

        experiment = self.get_experiment(experiment_id)

        if experiment is None:
            return None

        experiment["error"] = str(error)
        experiment["status"] = "failed"

        now = datetime.now(timezone.utc).isoformat()

        experiment["completed_at"] = now
        experiment["updated_at"] = now

        self._save_experiment(experiment)

        return experiment

    def delete_experiment(self, experiment_id):

        file_path = self._get_experiment_path(experiment_id)

        if not file_path.exists():
            return False

        file_path.unlink()

        return True

    def _save_experiment(self, experiment):

        file_path = self._get_experiment_path(experiment["id"])

        with file_path.open("w", encoding="utf-8") as file:

            json.dump(
                experiment,
                file,
                indent=4
            )

    def _get_experiment_path(self, experiment_id):

        return self.storage_path / f"{experiment_id}.json"
import json
import os
import tempfile
import threading

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


class ExperimentManager:

    VALID_STATUSES = {
        "created",
        "running",
        "completed",
        "failed",
        "cancelled"
    }

    TERMINAL_STATUSES = {"completed", "failed", "cancelled"}
    VALID_TRANSITIONS = {
        "created": {"running", "failed", "cancelled"},
        "running": {"completed", "failed", "cancelled"},
        "completed": set(),
        "failed": set(),
        "cancelled": set()
    }

    def __init__(self, storage_path=None, project_manager=None):

        if storage_path is None:
            storage_path = Path(__file__).resolve().parent / "data"

        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.project_manager = project_manager
        self._lock = threading.RLock()

    def create_experiment(self, project_id, name, configuration=None):

        if not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("A valid project ID is required.")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Experiment name cannot be empty.")

        if self.project_manager is not None:
            project = self.project_manager.get_project(project_id)
            if project is None:
                raise ValueError("The specified project does not exist.")

        if configuration is None:
            configuration = {}

        if not isinstance(configuration, dict):
            raise ValueError("Configuration must be a dictionary.")

        now = self._now()
        experiment = {
            "id": str(uuid4()),
            "project_id": project_id,
            "name": name.strip(),
            "configuration": configuration,
            "status": "created",
            "created_at": now,
            "updated_at": now,
            "started_at": None,
            "completed_at": None,
            "result": None,
            "error": None
        }

        with self._lock:
            self._save_experiment(experiment)

        return experiment

    def get_experiment(self, experiment_id):

        file_path = self._get_experiment_path(experiment_id)

        with self._lock:
            if not file_path.exists():
                return None

            with file_path.open("r", encoding="utf-8") as file:
                return json.load(file)

    def list_experiments(self, project_id=None):

        with self._lock:
            experiments = []

            for file_path in self.storage_path.glob("*.json"):
                with file_path.open("r", encoding="utf-8") as file:
                    experiment = json.load(file)

                if (
                    project_id is None
                    or experiment["project_id"] == project_id
                ):
                    experiments.append(experiment)

        return sorted(
            experiments,
            key=lambda experiment: experiment["created_at"],
            reverse=True
        )

    def update_configuration(self, experiment_id, configuration):

        if not isinstance(configuration, dict):
            raise ValueError("Configuration must be a dictionary.")

        with self._lock:
            experiment = self.get_experiment(experiment_id)
            if experiment is None:
                return None

            if experiment["status"] != "created":
                raise ValueError(
                    "Configuration can only be updated before execution."
                )

            experiment["configuration"] = configuration
            experiment["updated_at"] = self._now()
            self._save_experiment(experiment)
            return experiment

    def get_results(self, experiment_id):

        experiment = self.get_experiment(experiment_id)
        if experiment is None:
            return None
        return experiment["result"]

    def update_status(self, experiment_id, status):

        if not isinstance(status, str) or status not in self.VALID_STATUSES:
            raise ValueError("Invalid experiment status.")

        with self._lock:
            experiment = self.get_experiment(experiment_id)
            if experiment is None:
                return None

            current_status = experiment["status"]
            if status == current_status:
                return experiment

            if status not in self.VALID_TRANSITIONS[current_status]:
                raise ValueError(
                    f"Cannot transition experiment from {current_status} "
                    f"to {status}."
                )

            now = self._now()
            experiment["status"] = status

            if status == "running":
                experiment["started_at"] = now
                experiment["error"] = None

            if status in self.TERMINAL_STATUSES:
                experiment["completed_at"] = now

            experiment["updated_at"] = now
            self._save_experiment(experiment)
            return experiment

    def save_result(self, experiment_id, result):

        if not isinstance(result, dict):
            raise ValueError("Experiment result must be a dictionary.")

        with self._lock:
            experiment = self.get_experiment(experiment_id)
            if experiment is None:
                return None

            if experiment["status"] != "running":
                raise ValueError("Results can only be saved for a running experiment.")

            experiment["result"] = result
            experiment["status"] = "completed"
            now = self._now()
            experiment["completed_at"] = now
            experiment["updated_at"] = now
            self._save_experiment(experiment)
            return experiment

    def save_error(self, experiment_id, error):

        with self._lock:
            experiment = self.get_experiment(experiment_id)
            if experiment is None:
                return None

            if experiment["status"] not in {"created", "running"}:
                raise ValueError("Errors can only be recorded for active experiments.")

            experiment["error"] = str(error)
            experiment["status"] = "failed"
            now = self._now()
            experiment["completed_at"] = now
            experiment["updated_at"] = now
            self._save_experiment(experiment)
            return experiment

    def delete_experiment(self, experiment_id):

        file_path = self._get_experiment_path(experiment_id)
        with self._lock:
            if not file_path.exists():
                return False

            experiment = self.get_experiment(experiment_id)
            if experiment["status"] == "running":
                raise ValueError("A running experiment cannot be deleted.")

            file_path.unlink()
            return True

    def _save_experiment(self, experiment):

        file_path = self._get_experiment_path(experiment["id"])
        temporary_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.storage_path,
                prefix=f".{experiment['id']}.",
                suffix=".tmp",
                delete=False
            ) as file:
                temporary_path = Path(file.name)
                json.dump(experiment, file, indent=4)
                file.flush()
                os.fsync(file.fileno())

            os.replace(temporary_path, file_path)
        except Exception:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
            raise

    def _get_experiment_path(self, experiment_id):

        if (
            not isinstance(experiment_id, str)
            or not experiment_id
            or Path(experiment_id).name != experiment_id
            or experiment_id in {".", ".."}
        ):
            raise ValueError("Invalid experiment ID.")

        return self.storage_path / f"{experiment_id}.json"

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).isoformat()
