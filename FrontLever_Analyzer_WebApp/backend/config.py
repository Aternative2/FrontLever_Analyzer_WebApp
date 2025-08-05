import cv2

# --- MediaPipe & Detection ---
MIN_DETECTION_CONFIDENCE = 0.5
MIN_TRACKING_CONFIDENCE = 0.5
MIN_VISIBILITY_THRESHOLD = 0.5

# --- Physics Parameters ---
SEGMENT_MASSES = {
    "trunk": 0.58, 
    "thigh": 0.10, 
    "shank": 0.06
}
TOTAL_MASS_RATIO = SEGMENT_MASSES["trunk"] + 2 * SEGMENT_MASSES["thigh"] + 2 * SEGMENT_MASSES["shank"]

# --- Front Lever Detection ---
# Max vertical distance between shoulder and hip (normalized) to be considered a lever
LEVER_POSITION_THRESHOLD = 0.15 
# Max angle of the torso (in degrees) to be considered horizontal
LEVER_ANGLE_THRESHOLD_PHYSICS = 35.0 
LEVER_ANGLE_THRESHOLD_APPROX = 40.0

# --- UI & Styling ---
FONT = cv2.FONT_HERSHEY_SIMPLEX
COLORS = {
    "main": (0, 215, 255),       # Gold
    "secondary": (200, 200, 200), # Light Gray
    "dim": (100, 100, 100),       # Dark Gray
    "text": (255, 255, 255),     # White
    "active": (0, 255, 100),      # Green
    "standby": (0, 100, 255),     # Red/Orange
    "calib_in_progress": (0, 165, 255), # Orange
    "halo": cv2.COLORMAP_INFERNO
}

# --- Difficulty Levels ---
DIFFICULTY_LEVELS = {
    90: "MAXIMUM LEVER",
    70: "STRADDLE",
    50: "SINGLE LEG",
    30: "ADV. TUCK",
    10: "TUCK",
    0: "N/A"
}