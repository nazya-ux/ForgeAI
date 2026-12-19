from fastapi.testclient import TestClient

from backend.main import app


def main():

    print("\nStarting Project API tests...")

    with TestClient(app) as client:

        print("\nStep 1: Creating a project...")

        response = client.post(
            "/projects/",
            json={
                "name": "ForgeAI Research",
                "description": "Testing project API."
            }
        )

        assert response.status_code == 200

        project = response.json()
        project_id = project["id"]

        print("Project created successfully.")

        print("\nStep 2: Retrieving the project...")

        response = client.get(
            f"/projects/{project_id}"
        )

        assert response.status_code == 200
        assert response.json()["name"] == "ForgeAI Research"

        print("Project retrieved successfully.")

        print("\nStep 3: Listing projects...")

        response = client.get("/projects/")

        assert response.status_code == 200

        projects = response.json()

        assert any(
            item["id"] == project_id
            for item in projects
        )

        print("Project listing successful.")

        print("\nStep 4: Updating the project...")

        response = client.put(
            f"/projects/{project_id}",
            json={
                "name": "ForgeAI Updated",
                "description": "Updated through REST API."
            }
        )

        assert response.status_code == 200
        assert response.json()["name"] == "ForgeAI Updated"

        print("Project updated successfully.")

        print("\nStep 5: Deleting the project...")

        response = client.delete(
            f"/projects/{project_id}"
        )

        assert response.status_code == 200

        print("Project deleted successfully.")

        print("\nStep 6: Checking deleted project...")

        response = client.get(
            f"/projects/{project_id}"
        )

        assert response.status_code == 404

        print("Deleted project correctly returns 404.")

    print("\nAll Project API tests passed!")


if __name__ == "__main__":
    main()