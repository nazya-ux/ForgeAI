
from engines.vision.src.features import FeatureExtractor


extractor = FeatureExtractor()


def make_landmarks():
    """
    Create 21 synthetic hand landmarks.
    All points initially start at the origin.
    """
    landmarks = [
        {"x": 0.5, "y": 0.5, "z": 0.0}
        for _ in range(21)
    ]

    # Index finger: base, PIP, tip
    landmarks[5] = {"x": 0.4, "y": 0.6, "z": 0.0}
    landmarks[6] = {"x": 0.4, "y": 0.4, "z": 0.0}
    landmarks[8] = {"x": 0.4, "y": 0.2, "z": 0.0}

    return landmarks


# Test 1: Exactly 21 landmarks are accepted.
landmarks = make_landmarks()
features = extractor.extract(landmarks)

assert len(features["finger_states"]) == 5

# Test 2: Invalid landmark count is rejected.
try:
    extractor.extract(landmarks[:10])
    raise AssertionError("Expected ValueError for invalid landmarks")
except ValueError:
    pass

print("All feature extractor tests passed!")
