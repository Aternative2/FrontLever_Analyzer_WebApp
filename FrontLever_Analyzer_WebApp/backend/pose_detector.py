import mediapipe as mp
import cv2
import config

class PoseDetector:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=2,
            smooth_landmarks=True,
            enable_segmentation=True,
            min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE
        )
        print("✅ MediaPipe Pose Detector Initialized.")

    def process_frame(self, frame):
        """Processes a single frame to find pose landmarks and segmentation mask."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return self.pose.process(rgb_frame)

    def close(self):
        """Releases the pose model."""
        self.pose.close()