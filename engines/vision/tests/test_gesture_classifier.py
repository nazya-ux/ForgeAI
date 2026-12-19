from engines.vision.src.gesture_classifier import GestureClassifier


def make_features(index, middle, ring, little, thumb, pinch=0.5):
    fingers = {
        "index": index,
        "middle": middle,
        "ring": ring,
        "little": little,
        "thumb": thumb
    }

    return {
        "finger_states": fingers,
        "extended_fingers": sum(fingers.values()),
        "pinch_distance": pinch
    }


classifier = GestureClassifier()

# Test 1: Open palm
assert classifier.classify(
    make_features(True, True, True, True, True)
) == "OPEN_PALM"

# Test 2: Fist
assert classifier.classify(
    make_features(False, False, False, False, False)
) == "FIST"

# Test 3: Pointing
assert classifier.classify(
    make_features(True, False, False, False, False)
) == "POINTING"

# Test 4: Victory
assert classifier.classify(
    make_features(True, True, False, False, False)
) == "VICTORY"

# Test 5: Pinch
assert classifier.classify(
    make_features(True, True, True, True, True, pinch=0.02)
) == "PINCH"

# Test 6: Unknown
assert classifier.classify(
    make_features(False, True, False, True, False)
) == "UNKNOWN"

print("All gesture classifier tests passed!")

# Test 7: Pinch takes priority over open palm
features = make_features(
    True, True, True, True, True,
    pinch=0.02
)
assert classifier.classify(features) == "PINCH"

# Test 8: Open palm is not classified as pointing
features = make_features(
    True, True, True, True, True
)
assert classifier.classify(features) == "OPEN_PALM"

# Test 9: Pinch threshold boundary
features = make_features(
    False, False, False, False, False,
    pinch=0.05
)
assert classifier.classify(features) == "FIST"

print("Priority and boundary tests passed!")