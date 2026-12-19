
from engines.vision.src.features import FeatureExtractor

extractor = FeatureExtractor()

landmarks = [
    {"x": 0.0, "y": 0.0, "z": 0.0}
    for _ in range(21)
]

landmarks[5] = {"x": 0.2, "y": 0.5, "z": 0.0}
landmarks[17] = {"x": 0.8, "y": 0.5, "z": 0.0}
landmarks[4] = {"x": 0.1, "y": 0.2, "z": 0.0}


def thumb_spread_ratio(points):
    thumb_distance = extractor.calculate_distance(
        points[4], points[5]
    )

    palm_width = extractor.calculate_distance(
        points[5], points[17]
    )

    return thumb_distance / palm_width


original_ratio = thumb_spread_ratio(landmarks)

# Simulate a hand twice as large.
scaled_landmarks = [
    {
        "x": p["x"] * 2,
        "y": p["y"] * 2,
        "z": p["z"] * 2
    }
    for p in landmarks
]

scaled_ratio = thumb_spread_ratio(scaled_landmarks)

print("Original ratio:", original_ratio)
print("Scaled ratio:", scaled_ratio)

assert abs(original_ratio - scaled_ratio) < 1e-9

print("Thumb scale-normalization test passed!")
