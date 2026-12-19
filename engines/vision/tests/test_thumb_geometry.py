
from engines.vision.src.features import FeatureExtractor

extractor = FeatureExtractor()

landmarks = [
    {"x": 0.5, "y": 0.5, "z": 0.0}
    for _ in range(21)
]

# Straight thumb: angle approximately 180 degrees.
landmarks[2] = {"x": 0.1, "y": 0.5, "z": 0.0}
landmarks[3] = {"x": 0.3, "y": 0.5, "z": 0.0}
landmarks[4] = {"x": 0.5, "y": 0.5, "z": 0.0}

straight_angle = extractor.calculate_angle(
    landmarks[2], landmarks[3], landmarks[4]
)

assert straight_angle > 170

# Bent thumb: angle approximately 90 degrees.
landmarks[4] = {"x": 0.3, "y": 0.3, "z": 0.0}

bent_angle = extractor.calculate_angle(
    landmarks[2], landmarks[3], landmarks[4]
)

assert bent_angle < 150

print("Straight thumb angle:", straight_angle)
print("Bent thumb angle:", bent_angle)
print("Thumb geometry tests passed!")
