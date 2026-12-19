
from pathlib import Path


# ForgeAI project root directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]


# Engine locations.
CPU_ENGINE_PATH = PROJECT_ROOT / "build" / "cpu_bridge.exe"

VISION_ENGINE_PATH = PROJECT_ROOT / "engines" / "vision"


# Backend configuration.
APP_NAME = "ForgeAI"
APP_VERSION = "0.1.0"

HOST = "127.0.0.1"
PORT = 8000


# Backend environment.
DEBUG = True
