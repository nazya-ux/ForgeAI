
class GestureClassifier:

    def __init__(self, pinch_threshold=0.05):
        self.pinch_threshold = pinch_threshold

    def classify(self, features):
        """
        Classify a hand gesture using extracted features.
        """

        fingers = features["finger_states"]
        extended_count = features["extended_fingers"]
        pinch_distance = features["pinch_distance"]

        # Rule 1: Pinch
        if pinch_distance < self.pinch_threshold:
            return "PINCH"

        # Rule 2: Open palm
        if extended_count == 5:
            return "OPEN_PALM"

        # Rule 3: Fist
        if extended_count == 0:
            return "FIST"

        # Rule 4: Pointing
        if (
            fingers["index"]
            and not fingers["middle"]
            and not fingers["ring"]
            and not fingers["little"]
        ):
            return "POINTING"

        # Rule 5: Victory
        if (
            fingers["index"]
            and fingers["middle"]
            and not fingers["ring"]
            and not fingers["little"]
        ):
            return "VICTORY"

        return "UNKNOWN"
