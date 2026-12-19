
import cv2


class FrameCapture:

    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.camera = None

    def start(self):
        """Initialize webcam connection."""

        self.camera = cv2.VideoCapture(self.camera_index)

        if not self.camera.isOpened():
            raise RuntimeError("Could not open webcam.")

        print("[ForgeAI Vision] Camera initialized.")

    def read_frame(self):
        """Capture one frame from the webcam."""

        if self.camera is None:
            raise RuntimeError("Camera has not been started.")

        success, frame = self.camera.read()

        if not success:
            raise RuntimeError("Could not capture frame.")

        return frame

    def release(self):
        """Release webcam resources."""

        if self.camera is not None:
            self.camera.release()
            self.camera = None

        cv2.destroyAllWindows()
        print("[ForgeAI Vision] Camera released.")
