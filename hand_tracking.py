"""Track one hand and turn a pinch-and-release gesture into a flap."""

import math
from dataclasses import dataclass, field


@dataclass
class PinchGesture:
    close_threshold: float = 40
    open_threshold: float = 80
    _armed: bool = field(default=False, init=False)

    def update(self, distance):
        """Return True once per pinch/release; reset when the hand is lost."""
        if distance is None:
            self._armed = False
        elif distance < self.close_threshold:
            self._armed = True
        elif distance > self.open_threshold and self._armed:
            self._armed = False
            return True
        return False


class HandTracker:
    def __init__(self, camera_index=0, enabled=True):
        self.gesture = PinchGesture()
        self.camera = None
        self.hands = None
        self.status = "Keyboard mode | SPACE to flap"
        if not enabled:
            return

        import cv2
        import mediapipe as mp

        self.cv2 = cv2
        if not hasattr(mp, "solutions"):
            raise RuntimeError(
                "This game needs the MediaPipe Solutions API. "
                "Install the versions in requirements.txt."
            )
        self.camera = cv2.VideoCapture(camera_index)
        if not self.camera.isOpened():
            self.camera.release()
            self.camera = None
            self.status = "Camera unavailable | use SPACE"
            return

        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        try:
            self.hands = mp.solutions.hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.5,
            )
        except BaseException:
            self.camera.release()
            self.camera = None
            raise
        self.status = "Show one hand | SPACE also works"

    def poll(self):
        if self.camera is None:
            return False

        success, frame = self.camera.read()
        if not success or frame is None:
            self.status = "Camera unavailable | use SPACE"
            return self.gesture.update(None)

        frame = self.cv2.flip(frame, 1)
        rgb_frame = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False
        result = self.hands.process(rgb_frame)
        if not result.multi_hand_landmarks:
            self.status = "Show one hand | SPACE also works"
            return self.gesture.update(None)

        landmarks = result.multi_hand_landmarks[0].landmark
        height, width = frame.shape[:2]
        thumb, index = landmarks[4], landmarks[8]
        distance = math.hypot(
            (thumb.x - index.x) * width,
            (thumb.y - index.y) * height,
        )
        self.status = "Hand detected | pinch + release"
        return self.gesture.update(distance)

    def close(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None
        if self.hands is not None:
            self.hands.close()
            self.hands = None
