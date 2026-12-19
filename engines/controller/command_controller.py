
class CommandController:

    GESTURE_COMMAND_MAP = {
        "OPEN_PALM": "RESUME",
        "FIST": "PAUSE",
        "PINCH": "STEP"
    }

    def translate_gesture(self, gesture):
        """
        Convert a recognized gesture into a CPU command.

        Returns None if the gesture has no mapped command.
        """

        return self.GESTURE_COMMAND_MAP.get(gesture)
