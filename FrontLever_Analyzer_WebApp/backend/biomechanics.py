import numpy as np
import mediapipe as mp
from config import SEGMENT_MASSES, TOTAL_MASS_RATIO, LEVER_ANGLE_THRESHOLD_PHYSICS, MIN_VISIBILITY_THRESHOLD

class Biomechanics:
    def __init__(self):
        self.body_proportions = None
        self.max_com_displacement = None
        self.p = mp.solutions.pose.PoseLandmark

    def is_calibrated(self):
        return self.max_com_displacement is not None

    def calibrate(self, landmarks):
        """Calculates user's segment lengths and max COM displacement."""
        try:
            shoulder_l = np.array([landmarks[self.p.LEFT_SHOULDER.value].x, landmarks[self.p.LEFT_SHOULDER.value].y])
            shoulder_r = np.array([landmarks[self.p.RIGHT_SHOULDER.value].x, landmarks[self.p.RIGHT_SHOULDER.value].y])
            hip_l = np.array([landmarks[self.p.LEFT_HIP.value].x, landmarks[self.p.LEFT_HIP.value].y])
            hip_r = np.array([landmarks[self.p.RIGHT_HIP.value].x, landmarks[self.p.RIGHT_HIP.value].y])
            knee_l = np.array([landmarks[self.p.LEFT_KNEE.value].x, landmarks[self.p.LEFT_KNEE.value].y])
            knee_r = np.array([landmarks[self.p.RIGHT_KNEE.value].x, landmarks[self.p.RIGHT_KNEE.value].y])
            ankle_l = np.array([landmarks[self.p.LEFT_ANKLE.value].x, landmarks[self.p.LEFT_ANKLE.value].y])
            ankle_r = np.array([landmarks[self.p.RIGHT_ANKLE.value].x, landmarks[self.p.RIGHT_ANKLE.value].y])

            shoulder_center = (shoulder_l + shoulder_r) / 2
            hip_center = (hip_l + hip_r) / 2
            knee_center = (knee_l + knee_r) / 2
            ankle_center = (ankle_l + ankle_r) / 2

            l_trunk = np.linalg.norm(shoulder_center - hip_center)
            l_thigh = np.linalg.norm(hip_center - knee_center)
            l_shank = np.linalg.norm(knee_center - ankle_center)

            if l_trunk < 0.1 or l_thigh < 0.1: return

            self.body_proportions = {"trunk": l_trunk, "thigh": l_thigh, "shank": l_shank}
            m = SEGMENT_MASSES
            
            max_moment = (m["trunk"] * (l_trunk / 2) + 
                          2 * m["thigh"] * (l_trunk + l_thigh / 2) + 
                          2 * m["shank"] * (l_trunk + l_thigh + l_shank / 2))
                          
            self.max_com_displacement = max_moment / TOTAL_MASS_RATIO
            print(f"\n✅ CALIBRATED! Physics-based analysis enabled. Max COM displacement: {self.max_com_displacement:.3f}")

        except Exception as e:
            print(f"Calibration failed: {e}")

    def get_com_difficulty(self, landmarks):
        """Calculates difficulty based on the center of mass displacement."""
        shoulder_l, shoulder_r = landmarks[self.p.LEFT_SHOULDER.value], landmarks[self.p.RIGHT_SHOULDER.value]
        hip_l = landmarks[self.p.LEFT_HIP.value]
        
        body_angle_deg = abs(np.degrees(np.arctan2(hip_l.y - shoulder_l.y, abs(hip_l.x - shoulder_l.x) + 1e-6)))
        if body_angle_deg > LEVER_ANGLE_THRESHOLD_PHYSICS: return 0
        angle_factor = max(0, (LEVER_ANGLE_THRESHOLD_PHYSICS - body_angle_deg) / LEVER_ANGLE_THRESHOLD_PHYSICS)

        shoulder_center_x = (shoulder_l.x + shoulder_r.x) / 2
        total_moment_x, total_mass = 0, 0
        
        # This can be refactored further, but is kept for clarity
        body_parts = {
            "trunk": ([self.p.LEFT_SHOULDER, self.p.RIGHT_SHOULDER, self.p.LEFT_HIP, self.p.RIGHT_HIP], 4),
            "thigh_l": ([self.p.LEFT_HIP, self.p.LEFT_KNEE], 2), "thigh_r": ([self.p.RIGHT_HIP, self.p.RIGHT_KNEE], 2),
            "shank_l": ([self.p.LEFT_KNEE, self.p.LEFT_ANKLE], 2), "shank_r": ([self.p.RIGHT_KNEE, self.p.RIGHT_ANKLE], 2)
        }
        
        mass_keys = {"trunk": "trunk", "thigh_l": "thigh", "thigh_r": "thigh", "shank_l": "shank", "shank_r": "shank"}

        for part, (lm_indices, divisor) in body_parts.items():
            if all(landmarks[lm.value].visibility > MIN_VISIBILITY_THRESHOLD for lm in lm_indices):
                com_x = sum(landmarks[lm.value].x for lm in lm_indices) / divisor
                mass = SEGMENT_MASSES[mass_keys[part]]
                total_moment_x += mass * (com_x - shoulder_center_x)
                total_mass += mass
        
        if total_mass == 0: return 0

        current_displacement = abs(total_moment_x / total_mass)
        difficulty = (current_displacement / self.max_com_displacement) * 100
        return max(0, min(100, int(np.ceil(difficulty * angle_factor))))