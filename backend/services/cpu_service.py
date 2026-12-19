
import threading

from engines.controller.cpu_bridge import CPUBridge


class CPUService:

    VALID_COMMANDS = {"RESUME", "PAUSE", "STEP", "TICK"}

    def __init__(self, event_callback=None):
        self.cpu = None
        self.event_callback = event_callback
        self._lock = threading.RLock()

    def start(self):
        """
        Start the CPU engine if it is not already running.
        """

        with self._lock:
            if self.cpu is not None:
                return self.cpu.get_snapshot()

            self.cpu = CPUBridge()
            state = self.cpu.get_snapshot()
            self._publish("cpu.started", state)
            return state

    def get_state(self):
        """
        Return the current CPU state.
        """

        with self._lock:
            if self.cpu is None:
                raise RuntimeError("CPU engine is not started.")

            return self.cpu.get_snapshot()

    def execute_command(self, command):
        """
        Send a command to the CPU engine.
        """

        with self._lock:
            if self.cpu is None:
                raise RuntimeError("CPU engine is not started.")

            state = self.cpu.send_command(command)
            self._publish("cpu.state_changed", state)
            return state

    def execute_commands(self, commands):
        """Run a validated command sequence without interleaving service calls."""

        if (
            not isinstance(commands, list)
            or not commands
            or any(
                not isinstance(command, str)
                or command not in self.VALID_COMMANDS
                for command in commands
            )
        ):
            raise ValueError("A non-empty list of supported CPU commands is required.")

        with self._lock:
            initial_state = self.start()
            states = [initial_state]

            for command in commands:
                state = self.cpu.send_command(command)
                states.append(state)
                self._publish("cpu.state_changed", state)

            return states

    def stop(self):
        """
        Stop the CPU engine and release its process.
        """

        with self._lock:
            if self.cpu is not None:
                cpu = self.cpu
                state = self.cpu.get_snapshot()
                try:
                    cpu.close()
                finally:
                    for stream in (cpu.process.stdin, cpu.process.stdout):
                        if stream is not None:
                            stream.close()
                    self.cpu = None

                self._publish("cpu.stopped", state)
                return True

            return False

    def _publish(self, event_name, state):

        if self.event_callback is not None:
            self.event_callback(event_name, state)
