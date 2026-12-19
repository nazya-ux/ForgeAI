import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.api.cpu_routes import router as cpu_router
from backend.api.event_routes import router as event_router
from backend.api.experiment_routes import router as experiment_router
from backend.api.project_routes import router as project_router
from backend.api.vision_routes import router as vision_router
from backend.api.websocket_routes import router as websocket_router
from backend.core.config import APP_NAME, APP_VERSION
from backend.core.runtime import (
    cpu_service,
    vision_service,
    event_broker
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("[ForgeAI] Backend starting...")

    # Register the running asyncio event loop.
    event_broker.set_loop(asyncio.get_running_loop())

    print("[ForgeAI] Event Broker initialized.")

    try:
        yield
    finally:
        print("[ForgeAI] Backend shutting down...")

        try:
            vision_result = vision_service.stop()
            print(vision_result["message"])
        finally:
            try:
                stopped = cpu_service.stop()

                if stopped:
                    print("[ForgeAI] CPU engine stopped during shutdown.")
                else:
                    print("[ForgeAI] CPU engine was already stopped.")
            finally:
                event_broker.set_loop(None)
                print("[ForgeAI] Backend shutdown complete.")


app = FastAPI(
    title=f"{APP_NAME} Backend",
    description=(
        "Backend infrastructure for the ForgeAI "
        "Interactive Systems Engineering Workbench."
    ),
    version=APP_VERSION,
    lifespan=lifespan
)


# Register API routes.
app.include_router(cpu_router)
app.include_router(websocket_router)
app.include_router(vision_router)
app.include_router(event_router)
app.include_router(project_router)
app.include_router(experiment_router)


@app.get("/")
async def root():

    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "status": "online",
        "message": "ForgeAI backend is running."
    }


@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "backend": "operational"
    }
