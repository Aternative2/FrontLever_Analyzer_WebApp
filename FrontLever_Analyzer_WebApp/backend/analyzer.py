import cv2
from pose_detector import PoseDetector
from biomechanics import Biomechanics
from scoring import ScoreManager
from ui import Cv2UI
from effects import Effects

class FrontLeverAnalyzer:
    def __init__(self, debug_mode=False):
        # Initialize all modular components
        self.pose_detector = PoseDetector()
        self.biomechanics = Biomechanics()
        self.score_manager = ScoreManager(self.biomechanics)
        self.effects = Effects(debug_mode=debug_mode)
        self.ui = Cv2UI()
        
    def process_video(self, input_path, output_path):
        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened():
            print(f"Error: Could not open video file {input_path}")
            return
            
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_count = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_time = frame_count / fps
            
            # 1. Detect Pose
            results = self.pose_detector.process_frame(frame)
            
            # 2. Update Score and State
            landmarks = results.pose_landmarks.landmark if results.pose_landmarks else None
            smoothed_difficulty = self.score_manager.update(frame_time, landmarks)
            
            # 3. Apply Visual Effects
            processed_frame = self.effects.apply_glow(frame, results.segmentation_mask)
            self.effects.draw_skeleton(processed_frame, results.pose_landmarks)
            
            # 4. Draw UI
            ui_data = {
                'is_calibrated': self.is_calibrated,
                'is_holding': self.is_holding,
                'hold_duration': hold_duration,
                'score': self.score,
                'difficulty': difficulty,
                'body_angle': body_angle,
                'form_score': form_score
            }
            final_frame = self.ui.draw(processed_frame, **ui_data)

            out.write(final_frame)
            frame_count += 1
            
        print(f"\n\n✅ Processing complete! Final score: {int(self.score_manager.total_score / 10)}")
        cap.release()
        out.release()
        self.pose_detector.close()
        cv2.destroyAllWindows()