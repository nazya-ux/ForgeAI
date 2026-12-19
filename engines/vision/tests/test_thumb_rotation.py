
import math
from engines.vision.src.features import FeatureExtractor

extractor = FeatureExtractor()

landmarks = [
    {"x": 0.0, "y": 0.0, "z": 0.0}
    for _ in range(21)
]

landmarks[5] = {"x": 0.2, "y": 0.5, "z": 0.0}
landmarks[17] = {"x": 0.8, "y": 0.5, "z": 0.0}
landmarks[4] = {"x": 0.1, "y": 0.2, "z": 0.0}


def spread_ratio(points):
    thumb_distance = extractor.calculate_distance(
        points[4], points[5]
    )

    palm_width = extractor.calculate_distance(
        points[5], points[17]
    )

    return thumb_distance / palm_width


def rotate_point(point, degrees):
    angle = math.radians(degrees)

    return {
        "x": point["x"] * math.cos(angle)
             - point["y"] * math.sin(angle),
        "y": point["x"] * math.sin(angle)
             + point["y"] * math.cos(angle),
        "z": point["z"]
    }


original_ratio = spread_ratio(landmarks)

rotated_landmarks = [
    rotate_point(point, 90)
    for point in landmarks
]

rotated_ratio = spread_ratio(rotated_landmarks)

print("Original ratio:", original_ratio)
print("Rotated ratio:", rotated_ratio)

assert abs(original_ratio - rotated_ratio) < 1e-9

print("Thumb rotation test passed!")
