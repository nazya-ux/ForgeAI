
from engines.vision.src.features import FeatureExtractor


extractor = FeatureExtractor()

landmarks = [
    {"x": 0.0, "y": 0.0, "z": 0.0}
    for _ in range(21)
]

# Wrist
landmarks[0] = {"x": 0.0, "y": 0.0, "z": 0.0}

# Index MCP
landmarks[5] = {"x": 1.0, "y": 1.0, "z": 0.0}

# Pinky MCP
landmarks[17] = {"x": -1.0, "y": 2.0, "z": 0.0}

frame = extractor.calculate_palm_coordinate_frame(landmarks)

assert frame is not None

x_axis = frame["palm_direction"]
y_axis = frame["palm_width_direction"]
z_axis = frame["palm_normal_direction"]

axes = [x_axis, y_axis, z_axis]

# Check unit lengths.
for axis in axes:
    magnitude = extractor.calculate_distance(
        {"x": 0, "y": 0, "z": 0},
        axis
    )

    assert abs(magnitude - 1.0) < 1e-9

# Check perpendicularity.
assert abs(extractor.dot_product(x_axis, y_axis)) < 1e-9
assert abs(extractor.dot_product(y_axis, z_axis)) < 1e-9
assert abs(extractor.dot_product(z_axis, x_axis)) < 1e-9

print("X axis:", x_axis)
print("Y axis:", y_axis)
print("Z axis:", z_axis)

print("All axes have unit length.")
print("All axes are mutually perpendicular.")
print("3D palm coordinate frame test passed!")
