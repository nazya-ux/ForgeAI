
import math

from engines.vision.src.features import FeatureExtractor


extractor = FeatureExtractor()


def rotate_point(point, angle):
    """Rotate a 2D point around the origin."""

    radians = math.radians(angle)

    x = point["x"]
    y = point["y"]

    return {
        "x": x * math.cos(radians) - y * math.sin(radians),
        "y": x * math.sin(radians) + y * math.cos(radians),
        "z": point["z"]
    }


# Create a synthetic extended index finger.
landmarks = [
    {"x": 0.5, "y": 0.5, "z": 0.0}
    for _ in range(21)
]

landmarks[5] = {"x": 0.4, "y": 0.6, "z": 0.0}
landmarks[6] = {"x": 0.4, "y": 0.4, "z": 0.0}
landmarks[8] = {"x": 0.4, "y": 0.2, "z": 0.0}

# Rotate every landmark by 90 degrees.
rotated_landmarks = [
    rotate_point(point, 90)
    for point in landmarks
]

original_state = extractor.get_finger_states(landmarks)
rotated_state = extractor.get_finger_states(rotated_landmarks)
print("Original index state:", original_state["index"])
print("Rotated index state:", rotated_state["index"])

mcp = landmarks[5]
pip = landmarks[6]
tip = landmarks[8]

print("Original distances:")
print("MCP to PIP:", extractor.calculate_distance(mcp, pip))
print("MCP to TIP:", extractor.calculate_distance(mcp, tip))

mcp_r = rotated_landmarks[5]
pip_r = rotated_landmarks[6]
tip_r = rotated_landmarks[8]

print("Rotated distances:")
print("MCP to PIP:", extractor.calculate_distance(mcp_r, pip_r))
print("MCP to TIP:", extractor.calculate_distance(mcp_r, tip_r))
assert original_state["index"] is True
assert rotated_state["index"] is True

print("Rotation test passed!")
