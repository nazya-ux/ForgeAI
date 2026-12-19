
from fastapi import APIRouter, HTTPException

from backend.core.runtime import vision_service


router = APIRouter(
    prefix="/vision",
    tags=["Vision Engine"]
)


@router.post("/start")
async def start_vision():

    try:
        return vision_service.start()

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.post("/stop")
async def stop_vision():

    return vision_service.stop()


@router.get("/status")
async def get_vision_status():

    return vision_service.get_status()
