
class LandmarkExtractor:

    def extract(self, results):
        """
        Extract numerical landmark coordinates
        from MediaPipe detection results.
        """

        extracted_hands = []

        if not results.multi_hand_landmarks:
            return extracted_hands

        for hand_landmarks in results.multi_hand_landmarks:

            hand_data = []

            for landmark in hand_landmarks.landmark:

                point = {
                    "x": landmark.x,
                    "y": landmark.y,
                    "z": landmark.z
                }

                hand_data.append(point)

            extracted_hands.append(hand_data)

        return extracted_hands
