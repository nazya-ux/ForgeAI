
import math


class FeatureExtractor:

    FINGER_TIPS = [8, 12, 16, 20]
    FINGER_PIPS = [6, 10, 14, 18]
    FINGER_MCPS = [5, 9, 13, 17]

    # --------------------------------------------------
    # Basic Geometry
    # --------------------------------------------------

    def calculate_distance(self, point_a, point_b):
        dx = point_a["x"] - point_b["x"]
        dy = point_a["y"] - point_b["y"]
        dz = point_a["z"] - point_b["z"]

        return math.sqrt(dx**2 + dy**2 + dz**2)

    def dot_product(self, vector_a, vector_b):
        return (
            vector_a["x"] * vector_b["x"] +
            vector_a["y"] * vector_b["y"] +
            vector_a["z"] * vector_b["z"]
        )

    def normalize_vector(self, vector):
        magnitude = math.sqrt(
            vector["x"]**2 +
            vector["y"]**2 +
            vector["z"]**2
        )

        if magnitude == 0:
            return None

        return {
            "x": vector["x"] / magnitude,
            "y": vector["y"] / magnitude,
            "z": vector["z"] / magnitude
        }

    def subtract_vectors(self, vector_a, vector_b):
        return {
            "x": vector_a["x"] - vector_b["x"],
            "y": vector_a["y"] - vector_b["y"],
            "z": vector_a["z"] - vector_b["z"]
        }

    def cross_product(self, vector_a, vector_b):
        return {
            "x": (
                vector_a["y"] * vector_b["z"] -
                vector_a["z"] * vector_b["y"]
            ),
            "y": (
                vector_a["z"] * vector_b["x"] -
                vector_a["x"] * vector_b["z"]
            ),
            "z": (
                vector_a["x"] * vector_b["y"] -
                vector_a["y"] * vector_b["x"]
            )
        }


    def calculate_angle(self, a, b, c):
        ba = [
            a["x"] - b["x"],
            a["y"] - b["y"],
            a["z"] - b["z"]
        ]

        bc = [
            c["x"] - b["x"],
            c["y"] - b["y"],
            c["z"] - b["z"]
        ]

        dot_product = sum(
            x * y for x, y in zip(ba, bc)
        )

        magnitude_ba = math.sqrt(
            sum(x**2 for x in ba)
        )

        magnitude_bc = math.sqrt(
            sum(x**2 for x in bc)
        )

        if magnitude_ba == 0 or magnitude_bc == 0:
            return 0.0

        cosine = dot_product / (
            magnitude_ba * magnitude_bc
        )

        cosine = max(-1.0, min(1.0, cosine))

        return math.degrees(math.acos(cosine))

    # --------------------------------------------------
    # Palm Geometry
    # --------------------------------------------------

    def calculate_palm_center(self, landmarks):
        index_mcp = landmarks[5]
        pinky_mcp = landmarks[17]

        return {
            "x": (index_mcp["x"] + pinky_mcp["x"]) / 2,
            "y": (index_mcp["y"] + pinky_mcp["y"]) / 2,
            "z": (index_mcp["z"] + pinky_mcp["z"]) / 2
        }

    def calculate_palm_direction(self, landmarks):
        wrist = landmarks[0]
        palm_center = self.calculate_palm_center(landmarks)

        direction = {
            "x": palm_center["x"] - wrist["x"],
            "y": palm_center["y"] - wrist["y"],
            "z": palm_center["z"] - wrist["z"]
        }

        magnitude = math.sqrt(
            direction["x"]**2 +
            direction["y"]**2 +
            direction["z"]**2
        )

        if magnitude == 0:
            return None

        return {
            "x": direction["x"] / magnitude,
            "y": direction["y"] / magnitude,
            "z": direction["z"] / magnitude
        }

    def calculate_palm_width_direction(self, landmarks):
        index_mcp = landmarks[5]
        pinky_mcp = landmarks[17]

        direction = {
            "x": pinky_mcp["x"] - index_mcp["x"],
            "y": pinky_mcp["y"] - index_mcp["y"],
            "z": pinky_mcp["z"] - index_mcp["z"]
        }

        magnitude = math.sqrt(
            direction["x"]**2 +
            direction["y"]**2 +
            direction["z"]**2
        )

        if magnitude == 0:
            return None

        return {
            "x": direction["x"] / magnitude,
            "y": direction["y"] / magnitude,
            "z": direction["z"] / magnitude
        }


    def calculate_palm_coordinate_frame(self, landmarks):
        palm_direction = self.calculate_palm_direction(landmarks)
        palm_width_direction = self.calculate_palm_width_direction(landmarks)

        if palm_direction is None or palm_width_direction is None:
            return None

        # Remove the width vector's component along palm direction.
        projection = self.dot_product(
            palm_width_direction,
            palm_direction
        )

        projected_component = {
            "x": projection * palm_direction["x"],
            "y": projection * palm_direction["y"],
            "z": projection * palm_direction["z"]
        }

        orthogonal_width = self.subtract_vectors(
            palm_width_direction,
            projected_component
        )

        orthogonal_width = self.normalize_vector(
            orthogonal_width
        )

        if orthogonal_width is None:
            return None

        # Calculate the third perpendicular axis.
        normal_direction = self.cross_product(
            palm_direction,
            orthogonal_width
        )

        normal_direction = self.normalize_vector(
            normal_direction
        )

        if normal_direction is None:
            return None

        return {
            "palm_direction": palm_direction,
            "palm_width_direction": orthogonal_width,
            "palm_normal_direction": normal_direction
        }


    # --------------------------------------------------
    # Finger State Extraction
    # --------------------------------------------------

    def get_finger_states(self, landmarks):
        finger_states = {}

        finger_names = [
            "index", "middle", "ring", "little"
        ]

        for name, tip, pip, mcp in zip(
            finger_names,
            self.FINGER_TIPS,
            self.FINGER_PIPS,
            self.FINGER_MCPS
        ):
            angle = self.calculate_angle(
                landmarks[mcp],
                landmarks[pip],
                landmarks[tip]
            )

            finger_states[name] = angle > 150

        # Provisional thumb rule.
        finger_states["thumb"] = (
            landmarks[4]["x"] < landmarks[3]["x"]
        )

        return finger_states

    # --------------------------------------------------
    # Main Feature Extraction
    # --------------------------------------------------

    def extract(self, landmarks):
        if len(landmarks) != 21:
            raise ValueError(
                "Expected exactly 21 hand landmarks."
            )

        finger_states = self.get_finger_states(landmarks)

        thumb_angle = self.calculate_angle(
            landmarks[2],
            landmarks[3],
            landmarks[4]
        )

        thumb_distance = self.calculate_distance(
            landmarks[4],
            landmarks[5]
        )

        palm_width = self.calculate_distance(
            landmarks[5],
            landmarks[17]
        )

        thumb_spread_ratio = (
            thumb_distance / palm_width
            if palm_width > 0 else 0.0
        )

        wrist = landmarks[0]

        pinch_distance = self.calculate_distance(
            landmarks[4],
            landmarks[8]
        )

        extended_count = sum(finger_states.values())

        palm_center = self.calculate_palm_center(landmarks)
        palm_direction = self.calculate_palm_direction(landmarks)
        palm_width_direction = self.calculate_palm_width_direction(landmarks)

        return {
            "finger_states": finger_states,
            "extended_fingers": extended_count,
            "pinch_distance": pinch_distance,
            "thumb_angle": thumb_angle,
            "thumb_spread_ratio": thumb_spread_ratio,
            "wrist_position": wrist,
            "palm_center": palm_center,
            "palm_direction": palm_direction,
            "palm_width_direction": palm_width_direction
        }
