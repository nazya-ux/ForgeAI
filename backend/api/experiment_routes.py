from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.core.runtime import (
    experiment_executor,
    experiment_manager,
    project_manager,
    publish_event
)


router = APIRouter(
    prefix="/experiments",
    tags=["Experiment Management"]
)


class ExperimentCreateRequest(BaseModel):
    project_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    configuration: dict[str, Any] = Field(default_factory=dict)


class ExperimentConfigurationRequest(BaseModel):
    configuration: dict[str, Any]


class ExperimentStatusRequest(BaseModel):
    status: Literal["created", "running", "completed", "failed", "cancelled"]


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_experiment(request: ExperimentCreateRequest):

    try:
        experiment = experiment_manager.create_experiment(
            project_id=request.project_id,
            name=request.name,
            configuration=request.configuration
        )
    except ValueError as error:
        status_code = 404 if "project does not exist" in str(error) else 400
        raise HTTPException(status_code=status_code, detail=str(error))

    publish_event(
        "experiment.created",
        "experiment",
        {
            "experiment_id": experiment["id"],
            "project_id": experiment["project_id"]
        }
    )
    return experiment


@router.get("/")
async def list_experiments(
    project_id: str | None = Query(default=None, min_length=1)
):

    if project_id is not None and project_manager.get_project(project_id) is None:
        raise HTTPException(status_code=404, detail="Project not found.")

    return experiment_manager.list_experiments(project_id=project_id)


@router.get("/{experiment_id}")
async def get_experiment(experiment_id: str):

    experiment = experiment_manager.get_experiment(experiment_id)
    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found.")

    return experiment


@router.put("/{experiment_id}/configuration")
async def update_experiment_configuration(
    experiment_id: str,
    request: ExperimentConfigurationRequest
):

    try:
        experiment = experiment_manager.update_configuration(
            experiment_id, request.configuration
        )
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))

    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found.")

    publish_event(
        "experiment.configuration_updated",
        "experiment",
        {"experiment_id": experiment_id}
    )
    return experiment


@router.patch("/{experiment_id}/status")
async def update_experiment_status(
    experiment_id: str,
    request: ExperimentStatusRequest
):

    try:
        experiment = experiment_manager.update_status(
            experiment_id, request.status
        )
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))

    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found.")

    publish_event(
        "experiment.status_changed",
        "experiment",
        {
            "experiment_id": experiment_id,
            "status": experiment["status"]
        }
    )
    return experiment


@router.post("/{experiment_id}/run")
async def execute_experiment(experiment_id: str):

    try:
        experiment = experiment_executor.execute(experiment_id)
    except RuntimeError as error:
        raise HTTPException(status_code=409, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))

    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found.")

    return experiment


@router.get("/{experiment_id}/results")
async def get_experiment_results(experiment_id: str):

    experiment = experiment_manager.get_experiment(experiment_id)
    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found.")
    if experiment["result"] is None:
        raise HTTPException(
            status_code=409,
            detail="Experiment results are not available."
        )

    return {
        "experiment_id": experiment_id,
        "result": experiment["result"]
    }


@router.delete("/{experiment_id}")
async def delete_experiment(experiment_id: str):

    try:
        deleted = experiment_manager.delete_experiment(experiment_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))

    if not deleted:
        raise HTTPException(status_code=404, detail="Experiment not found.")

    publish_event(
        "experiment.deleted",
        "experiment",
        {"experiment_id": experiment_id}
    )
    return {
        "message": "Experiment deleted successfully.",
        "experiment_id": experiment_id
    }
