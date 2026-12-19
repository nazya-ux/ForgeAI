
import json
import subprocess
from pathlib import Path


class CPUBridge:

    def __init__(self):

        # Locate the ForgeAI project root.
        self.project_root = Path(__file__).resolve().parents[2]

        # Locate the compiled C++ executable.
        self.executable = (
            self.project_root / "build" / "cpu_bridge.exe"
        )

        if not self.executable.exists():
            raise FileNotFoundError(
                f"CPU bridge executable not found: {self.executable}"
            )

        # Start the persistent C++ CPU process.
        self.process = subprocess.Popen(
            [str(self.executable)],
            cwd=str(self.project_root),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=None,
            text=True,
            bufsize=1
        )

        # Read the initial CPU state.
        self.state = self._read_state()

        print("[ForgeAI] CPU Bridge connected.")

    @property
    def execution_trace(self):
        """
        Return the complete CPU execution history.
        """
        return self.state.get("execution_trace", [])

    @property
    def registers(self):
        """
        Return the current values of all eight CPU registers.
        """
        return self.state.get("registers", [])

    @property
    def memory(self):
        """
        Return the complete 256-byte CPU memory.
        """
        return self.state.get("memory", [])

    @property
    def pc(self):
        """
        Return the current program counter.
        """
        return self.state.get("pc", 0)

    @property
    def current_instruction(self):
        """
        Return the instruction currently pointed to by the PC.
        """
        return self.state.get("current_instruction")

    def _read_state(self):

        if self.process.stdout is None:
            raise RuntimeError(
                "CPU bridge output is unavailable."
            )

        response = self.process.stdout.readline()

        if not response:
            raise RuntimeError(
                "CPU bridge stopped unexpectedly."
            )

        return json.loads(response)

    def send_command(self, command):

        allowed_commands = {
            "RESUME",
            "PAUSE",
            "STEP",
            "TICK"
        }

        if command not in allowed_commands:
            raise ValueError(
                f"Invalid CPU command: {command}"
            )

        if self.process.poll() is not None:
            raise RuntimeError(
                "CPU bridge is not running."
            )

        self.process.stdin.write(command + "\n")
        self.process.stdin.flush()

        self.state = self._read_state()

        return self.state

    def close(self):

        if self.process.poll() is None:

            self.process.stdin.write("QUIT\n")
            self.process.stdin.flush()

            self.process.wait()

        print("[ForgeAI] CPU Bridge disconnected.")

    @property
    def is_running(self):
        """
        Return whether the CPU is currently running.
        """
        return self.state.get("running", False)

    @property
    def is_halted(self):
        """
        Return whether the CPU has halted.
        """
        return self.state.get("halted", False)

    def get_snapshot(self):
        """
        Return a complete snapshot of the current CPU state.
        """

        return {
            "running": self.is_running,
            "halted": self.is_halted,
            "pc": self.pc,
            "current_instruction": self.current_instruction,
            "registers": self.registers.copy(),
            "memory": self.memory.copy(),
            "execution_trace": self.execution_trace.copy()
        }
