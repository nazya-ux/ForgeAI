
from engines.controller.command_controller import CommandController


controller = CommandController()

assert controller.translate_gesture("OPEN_PALM") == "RESUME"
assert controller.translate_gesture("FIST") == "PAUSE"
assert controller.translate_gesture("PINCH") == "STEP"

assert controller.translate_gesture("POINTING") is None
assert controller.translate_gesture("VICTORY") is None
assert controller.translate_gesture("UNKNOWN") is None

print("All command controller tests passed!")
