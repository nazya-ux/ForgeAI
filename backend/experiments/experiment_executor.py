import threading


class ExperimentExecutor:

    CPU_COMMANDS = {"RESUME", "PAUSE", "STEP", "TICK"}
    VISION_OPERATIONS = {"start", "status", "stop"}

    def __init__(
        self,
        experiment_manager,
        cpu_service,
        vision_service,
        event_callback=None
    ):
        self.experiment_manager = experiment_manager
        self.cpu_service = cpu_service
        self.vision_service = vision_service
        self.event_callback = event_callback
        self._execution_lock = threading.Lock()

    def execute(self, experiment_id):

        experiment = self.experiment_manager.get_experiment(experiment_id)
        if experiment is None:
            return None

        if not self._execution_lock.acquire(blocking=False):
            raise RuntimeError("Another experiment is currently executing.")

        try:
            if experiment["status"] != "created":
                raise ValueError("Only created experiments can be executed.")

            experiment = self.experiment_manager.update_status(
                experiment_id, "running"
            )
            self._publish("experiment.started", experiment)

            try:
                result = self._run_configuration(experiment["configuration"])
                experiment = self.experiment_manager.save_result(
                    experiment_id, result
                )
                self._publish("experiment.completed", experiment)
            except Exception as error:
                experiment = self.experiment_manager.save_error(
                    experiment_id, error
                )
                self._publish("experiment.failed", experiment)

            return experiment
        finally:
            self._execution_lock.release()

    def _run_configuration(self, configuration):

        if not isinstance(configuration, dict):
            raise ValueError("Experiment configuration must be a dictionary.")

        engine = configuration.get("engine")
        if engine == "cpu":
            return self._run_cpu(configuration)
        if engine == "vision":
            return self._run_vision(configuration)

        raise ValueError("Configuration engine must be 'cpu' or 'vision'.")

    def _run_cpu(self, configuration):

        commands = configuration.get("commands")
        if (
            not isinstance(commands, list)
            or not commands
            or any(
                not isinstance(command, str)
                or command not in self.CPU_COMMANDS
                for command in commands
            )
        ):
            raise ValueError(
                "CPU experiments require a non-empty list of supported commands."
            )

        states = self.cpu_service.execute_commands(commands)

        return {
            "engine": "cpu",
            "commands": commands,
            "states": states
        }

    def _run_vision(self, configuration):

        operation = configuration.get("operation")
        if operation not in self.VISION_OPERATIONS:
            raise ValueError(
                "Vision experiments require operation 'start', 'status', "
                "or 'stop'."
            )

        if operation == "start":
            result = self.vision_service.start()
        elif operation == "status":
            result = self.vision_service.get_status()
        else:
            result = self.vision_service.stop()

        return {
            "engine": "vision",
            "operation": operation,
            "service": result
        }

    def _publish(self, event_name, experiment):

        if self.event_callback is not None:
            self.event_callback(event_name, {
                "experiment_id": experiment["id"],
                "project_id": experiment["project_id"],
                "status": experiment["status"]
            })
