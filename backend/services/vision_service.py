
import json
import subprocess
import sys
import threading

from backend.core.config import PROJECT_ROOT


class VisionService:

    EVENT_PREFIX = "FORGEAI_EVENT:"

    def __init__(self, event_callback=None):

        self.process = None
        self.event_callback = event_callback

        self.reader_thread = None

        self.running = False
        self._lock = threading.RLock()

    def start(self):

        with self._lock:
            if self.process is not None and self.process.poll() is None:
                return {
                    "status": "already_running",
                    "message": "Vision Engine is already running."
                }

            command = [
                sys.executable,
                "-m",
                "engines.vision.main",
                "--backend"
            ]

            self.process = subprocess.Popen(
                command,
                cwd=PROJECT_ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1
            )

            self.running = True

            self.reader_thread = threading.Thread(
                target=self._read_output,
                daemon=True
            )

            self.reader_thread.start()

            return {
                "status": "started",
                "message": "Vision Engine process started.",
                "pid": self.process.pid
            }

    def _read_output(self):

        if self.process is None:
            return

        for line in self.process.stdout:

            line = line.strip()

            if not line:
                continue

            if line.startswith(self.EVENT_PREFIX):

                try:
                    event_data = json.loads(
                        line[len(self.EVENT_PREFIX):]
                    )

                    if self.event_callback is not None:
                        self.event_callback(event_data)

                except (json.JSONDecodeError, Exception) as error:
                    print(
                        f"[ForgeAI VisionService] Event error: {error}"
                    )

            else:
                print(f"[Vision Engine] {line}")

        self.running = False

    def stop(self):

        with self._lock:
            if self.process is None:
                return {
                    "status": "stopped",
                    "message": "Vision Engine is not running."
                }

            if self.process.poll() is None:

                self.process.terminate()

                try:
                    self.process.wait(timeout=5)

                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait()

            self.running = False

            if self.reader_thread is not None:
                self.reader_thread.join(timeout=2)

            self.process = None
            self.reader_thread = None

            return {
                "status": "stopped",
                "message": "Vision Engine stopped."
            }

    def get_status(self):

        with self._lock:
            if self.process is None:
                return {"running": False}

            return {
                "running": self.process.poll() is None,
                "pid": self.process.pid
            }
