
from engines.vision.src.features import FeatureExtractor

extractor = FeatureExtractor()

landmarks = [
    {"x": 0.5, "y": 0.5, "z": 0.0}
    for _ in range(21)
]

# Make MCP, PIP and TIP overlap for the index finger.
landmarks[5] = {"x": 0.4, "y": 0.4, "z": 0.0}
landmarks[6] = {"x": 0.4, "y": 0.4, "z": 0.0}
landmarks[8] = {"x": 0.4, "y": 0.4, "z": 0.0}

finger_states = extractor.get_finger_states(landmarks)

print("Index finger state:", finger_states["index"])

assert finger_states["index"] is False

print("Degenerate landmark test passed!")
