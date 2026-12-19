
from engines.vision.src.features import FeatureExtractor

extractor = FeatureExtractor()

landmarks = [
    {"x": 0.5, "y": 0.5, "z": 0.0}
    for _ in range(21)
]

# Each finger has three relevant landmarks:
# MCP, PIP, TIP.

# Index: straight
landmarks[5] = {"x": 0.1, "y": 0.5, "z": 0.0}
landmarks[6] = {"x": 0.1, "y": 0.3, "z": 0.0}
landmarks[8] = {"x": 0.1, "y": 0.1, "z": 0.0}

# Middle: bent
landmarks[9] = {"x": 0.3, "y": 0.5, "z": 0.0}
landmarks[10] = {"x": 0.3, "y": 0.3, "z": 0.0}
landmarks[12] = {"x": 0.4, "y": 0.4, "z": 0.0}

# Ring: straight
landmarks[13] = {"x": 0.5, "y": 0.5, "z": 0.0}
landmarks[14] = {"x": 0.5, "y": 0.3, "z": 0.0}
landmarks[16] = {"x": 0.5, "y": 0.1, "z": 0.0}

# Little: bent
landmarks[17] = {"x": 0.7, "y": 0.5, "z": 0.0}
landmarks[18] = {"x": 0.7, "y": 0.3, "z": 0.0}
landmarks[20] = {"x": 0.8, "y": 0.4, "z": 0.0}

states = extractor.get_finger_states(landmarks)

print(states)

assert states["index"] is True
assert states["middle"] is False
assert states["ring"] is True
assert states["little"] is False

print("All four finger tests passed!")
