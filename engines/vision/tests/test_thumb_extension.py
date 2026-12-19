
from engines.vision.src.features import FeatureExtractor

extractor = FeatureExtractor()

# Thumb close to the index MCP.
thumb_close = {"x": 0.31, "y": 0.50, "z": 0.0}
index_mcp = {"x": 0.30, "y": 0.50, "z": 0.0}

# Thumb farther away from the index MCP.
thumb_extended = {"x": 0.60, "y": 0.50, "z": 0.0}

close_distance = extractor.calculate_distance(
    thumb_close, index_mcp
)

extended_distance = extractor.calculate_distance(
    thumb_extended, index_mcp
)

print("Close thumb distance:", close_distance)
print("Extended thumb distance:", extended_distance)

assert extended_distance > close_distance

print("Thumb separation test passed!")
