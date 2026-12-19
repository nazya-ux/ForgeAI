
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.core.runtime import cpu_service


router = APIRouter(
    prefix="/cpu",
    tags=["CPU Engine"]
)


class CPUCommandRequest(BaseModel):
    command: Literal["RESUME", "PAUSE", "STEP", "TICK"]


@router.post("/start")
async def start_cpu():
    try:
        state = cpu_service.start()

        return {
            "message": "CPU engine started.",
            "state": state
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/state")
async def get_cpu_state():
    try:
        return cpu_service.get_state()

    except RuntimeError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.post("/command")
async def execute_cpu_command(request: CPUCommandRequest):
    try:
        cpu_service.execute_command(request.command)

        return {
            "message": f"Command {request.command} executed.",
            "state": cpu_service.get_state()
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.post("/stop")
async def stop_cpu():
    stopped = cpu_service.stop()

    return {
        "message": (
            "CPU engine stopped."
            if stopped
            else "CPU engine was already stopped."
        ),
        "stopped": stopped
    }
