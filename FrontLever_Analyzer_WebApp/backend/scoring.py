import numpy as np
import mediapipe as mp
from collections import deque
from config import LEVER_POSITION_THRESHOLD, LEVER_ANGLE_THRESHOLD_APPROX, MIN_VISIBILITY_THRESHOLD

class ScoreManager:
    def __init__(self, biomechanics_module):
        self.biomechanics = biomechanics_module
        self.p = mp.solutions.pose.PoseLandmark
        
        # State tracking
        self.is_holding = False
        self.hold_start_time = None
        self.current_hold_duration = 0
        self.total_score = 0
        
        # Smoothing and difficulty
        self.difficulty_history = deque(maxlen=10) # Smooths difficulty reading
        self.last_valid_difficulty = 0

    def is_front_lever_position(self, landmarks):
        """Checks if the body is in a horizontal front lever pose."""
        if not landmarks: return False
        shoulder_l = landmarks[self.p.LEFT_SHOULDER.value]
        hip_l = landmarks[self.p.LEFT_HIP.value]
        
        if not (shoulder_l.visibility > 0.4 and hip_l.visibility > 0.4): return False
        
        body_height_diff = abs(shoulder_l.y - hip_l.y)
        return body_height_diff < LEVER_POSITION_THRESHOLD

    def _get_approximate_difficulty(self, landmarks):
        """Fallback difficulty metric for pre-calibration phase."""
        shoulder_l, shoulder_r = landmarks[self.p.LEFT_SHOULDER.value], landmarks[self.p.RIGHT_SHOULDER.value]
        hip_l, hip_r = landmarks[self.p.LEFT_HIP.value], landmarks[self.p.RIGHT_HIP.value]

        shoulder_y = (shoulder_l.y + shoulder_r.y) / 2
        hip_y = (hip_l.y + hip_r.y) / 2
        body_angle_deg = abs(np.degrees(np.arctan2(hip_y - shoulder_y, abs(hip_l.x - shoulder_l.x) + 1e-6)))
        
        if body_angle_deg > LEVER_ANGLE_THRESHOLD_APPROX: return 0
        angle_factor = max(0, (LEVER_ANGLE_THRESHOLD_APPROX - body_angle_deg) / LEVER_ANGLE_THRESHOLD_APPROX)

        knee_l, knee_r = landmarks[self.p.LEFT_KNEE.value], landmarks[self.p.RIGHT_KNEE.value]
        ankle_l, ankle_r = landmarks[self.p.LEFT_ANKLE.value], landmarks[self.p.RIGHT_ANKLE.value]

        difficulty = 0
        legs_visible = all(lm.visibility > MIN_VISIBILITY_THRESHOLD for lm in [knee_l, knee_r, ankle_l, ankle_r])

        if legs_visible:
            hip_to_ankle_normalized = abs(((ankle_l.y + ankle_r.y) / 2) - hip_y)
            leg_spread = abs(ankle_l.x - ankle_r.x)
            
            if hip_to_ankle_normalized > 0.3:
                difficulty = 100 if leg_spread < 0.3 else 70 # Full / Straddle
            elif hip_to_ankle_normalized > 0.15:
                difficulty = 50 # Single Leg
            else:
                difficulty = 30 # Advanced Tuck
        else:
            difficulty = 20 # Assume Tuck
        
        return int(difficulty * angle_factor)
    
    def get_difficulty(self, landmarks):
        """Routes to the correct difficulty calculation."""
        if not self.biomechanics.is_calibrated():
            # Attempt to calibrate if key landmarks are visible
            p = self.p
            if all(landmarks[lm.value].visibility > 0.7 for lm in [p.LEFT_SHOULDER, p.RIGHT_SHOULDER, p.LEFT_HIP, p.RIGHT_HIP, p.LEFT_KNEE, p.RIGHT_KNEE]):
                self.biomechanics.calibrate(landmarks)

        # Use the appropriate calculation method
        if self.biomechanics.is_calibrated():
            return self.biomechanics.get_com_difficulty(landmarks)
        else:
            return self._get_approximate_difficulty(landmarks)
            
    def update(self, frame_time, landmarks):
        """Update state, score, and difficulty based on new landmarks."""
        if landmarks and self.is_front_lever_position(landmarks):
            if not self.is_holding:
                print("\n✅ HOLDING | ", end="")
                self.is_holding = True
                self.hold_start_time = frame_time
            
            self.current_hold_duration = frame_time - self.hold_start_time
            
            difficulty = self.get_difficulty(landmarks)
            self.difficulty_history.append(difficulty)
            smoothed_difficulty = int(np.mean(self.difficulty_history))
            
            # Update score based on time and difficulty
            self.total_score += smoothed_difficulty 
            
            mode = "Physics" if self.biomechanics.is_calibrated() else "Approx"
            print(f"\r✅ HOLDING ({mode}) | Time: {self.current_hold_duration:5.2f}s | Difficulty: {smoothed_difficulty:3d}% | Score: {int(self.total_score / 10):8d}", end="")
            
            return smoothed_difficulty
        else:
            if self.is_holding:
                print(f"\n⏹️ HOLD ENDED | Final Duration: {self.current_hold_duration:.2f}s")
                self.difficulty_history.clear()
            
            self.is_holding = False
            self.current_hold_duration = 0
            self.hold_start_time = None
            
            print(f"\r>> STANDBY... searching for front lever pose. {'':<30}", end="")
            
            return 0