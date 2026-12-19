import json

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


class ProjectManager:

    def __init__(self, storage_path=None):

        if storage_path is None:
            storage_path = (
                Path(__file__).resolve().parent / "data"
            )

        self.storage_path = Path(storage_path)

        self.storage_path.mkdir(
            parents=True,
            exist_ok=True
        )

    def create_project(self, name, description=""):

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Project name cannot be empty.")

        project_id = str(uuid4())

        project = {
            "id": project_id,
            "name": name.strip(),
            "description": description,
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "updated_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "experiments": []
        }

        self._save_project(project)

        return project

    def get_project(self, project_id):

        file_path = self._get_project_path(project_id)

        if not file_path.exists():
            return None

        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def list_projects(self):

        projects = []

        for file_path in self.storage_path.glob("*.json"):

            with file_path.open("r", encoding="utf-8") as file:
                projects.append(json.load(file))

        return sorted(
            projects,
            key=lambda project: project["created_at"],
            reverse=True
        )

    def update_project(
        self,
        project_id,
        name=None,
        description=None
    ):

        project = self.get_project(project_id)

        if project is None:
            return None

        if name is not None:

            if not isinstance(name, str) or not name.strip():
                raise ValueError("Project name cannot be empty.")

            project["name"] = name.strip()

        if description is not None:
            project["description"] = description

        project["updated_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        self._save_project(project)

        return project

    def delete_project(self, project_id):

        file_path = self._get_project_path(project_id)

        if not file_path.exists():
            return False

        file_path.unlink()

        return True

    def _save_project(self, project):

        file_path = self._get_project_path(project["id"])

        with file_path.open("w", encoding="utf-8") as file:

            json.dump(
                project,
                file,
                indent=4
            )

    def _get_project_path(self, project_id):

        return self.storage_path / f"{project_id}.json"