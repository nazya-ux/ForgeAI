
from engines.vision.src.features import FeatureExtractor

extractor = FeatureExtractor()

# Create 21 synthetic landmarks.
landmarks = [
    {"x": 0.5, "y": 0.5, "z": 0.0}
    for _ in range(21)
]

# Index finger:
# MCP -> PIP -> TIP
# The finger bends at the PIP joint.

landmarks[5] = {"x": 0.3, "y": 0.5, "z": 0.0}
landmarks[6] = {"x": 0.4, "y": 0.5, "z": 0.0}
landmarks[8] = {"x": 0.5, "y": 0.6, "z": 0.0}

finger_states = extractor.get_finger_states(landmarks)

print("Index finger extended:", finger_states["index"])

assert finger_states["index"] is False

print("Bent finger test passed!")
