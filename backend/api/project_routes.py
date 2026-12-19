from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.core.runtime import (
    experiment_manager,
    project_manager,
    publish_event
)


router = APIRouter(
    prefix="/projects",
    tags=["Project Management"]
)


class ProjectCreateRequest(BaseModel):

    name: str
    description: str = ""


class ProjectUpdateRequest(BaseModel):

    name: str | None = None
    description: str | None = None


@router.post("/")
async def create_project(request: ProjectCreateRequest):

    try:

        project = project_manager.create_project(
            name=request.name,
            description=request.description
        )

        publish_event(
            "project.created",
            "project",
            {"project_id": project["id"]}
        )
        return project

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/")
async def list_projects():

    return project_manager.list_projects()


@router.get("/{project_id}")
async def get_project(project_id: str):

    project = project_manager.get_project(project_id)

    if project is None:

        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    return project


@router.put("/{project_id}")
async def update_project(
    project_id: str,
    request: ProjectUpdateRequest
):

    try:

        project = project_manager.update_project(
            project_id=project_id,
            name=request.name,
            description=request.description
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    if project is None:

        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    publish_event(
        "project.updated",
        "project",
        {"project_id": project_id}
    )
    return project


@router.delete("/{project_id}")
async def delete_project(project_id: str):

    if project_manager.get_project(project_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    if experiment_manager.list_experiments(project_id=project_id):
        raise HTTPException(
            status_code=409,
            detail="Project cannot be deleted while it has experiments."
        )

    deleted = project_manager.delete_project(project_id)

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    publish_event(
        "project.deleted",
        "project",
        {"project_id": project_id}
    )

    return {
        "message": "Project deleted successfully.",
        "project_id": project_id
    }