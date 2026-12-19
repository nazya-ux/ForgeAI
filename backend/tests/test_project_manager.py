import tempfile

from pathlib import Path

from backend.projects.project_manager import ProjectManager


def main():

    with tempfile.TemporaryDirectory() as temp_dir:

        manager = ProjectManager(
            storage_path=Path(temp_dir)
        )

        print("\nStep 1: Creating a project...")

        project = manager.create_project(
            name="Vision CPU Integration",
            description="Testing Vision-to-CPU experiments."
        )

        assert project["name"] == "Vision CPU Integration"
        assert project["id"] is not None
        assert project["experiments"] == []

        print("Project created successfully.")

        print("\nStep 2: Retrieving the project...")

        retrieved = manager.get_project(project["id"])

        assert retrieved["name"] == project["name"]

        print("Project retrieved successfully.")

        print("\nStep 3: Listing projects...")

        projects = manager.list_projects()

        assert len(projects) == 1
        assert projects[0]["id"] == project["id"]

        print("Project listing successful.")

        print("\nStep 4: Updating the project...")

        updated = manager.update_project(
            project["id"],
            name="ForgeAI Vision Experiment",
            description="Updated project description."
        )

        assert updated["name"] == "ForgeAI Vision Experiment"
        assert updated["description"] == "Updated project description."

        print("Project updated successfully.")

        print("\nStep 5: Testing persistence...")

        reloaded = manager.get_project(project["id"])

        assert reloaded["name"] == "ForgeAI Vision Experiment"

        print("Project persistence verified.")

        print("\nStep 6: Deleting the project...")

        deleted = manager.delete_project(project["id"])

        assert deleted is True
        assert manager.get_project(project["id"]) is None

        print("Project deleted successfully.")

        print("\nAll Project Manager tests passed!")


if __name__ == "__main__":
    main()