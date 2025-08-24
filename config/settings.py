# Configuration settings for the pose detection system
import os

# Base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DATA_DIR = os.path.join(BASE_DIR, 'models_data')

# Ensure models_data directory exists
os.makedirs(MODELS_DATA_DIR, exist_ok=True)

# YOLO model configuration
YOLO_MODEL_NAME = 'yolo11n.pt'
YOLO_MODEL_PATH = os.path.join(MODELS_DATA_DIR, YOLO_MODEL_NAME)

# MediaPipe model configuration
MEDIAPIPE_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task"
MEDIAPIPE_MODEL_NAME = "pose_landmarker_full.task"
MEDIAPIPE_MODEL_PATH = os.path.join(MODELS_DATA_DIR, MEDIAPIPE_MODEL_NAME)

# Target landmarks for pose detection
TARGET_LANDMARKS = {
    'LEFT_SHOULDER': 11,
    'RIGHT_SHOULDER': 12,
    'LEFT_ELBOW': 13,
    'RIGHT_ELBOW': 14,
    'LEFT_WRIST': 15,
    'RIGHT_WRIST': 16,
}

# Target connections for drawing pose skeleton
TARGET_CONNECTIONS = [
    (11, 12),  # LEFT_SHOULDER to RIGHT_SHOULDER
    (11, 13),  # LEFT_SHOULDER to LEFT_ELBOW
    (12, 14),  # RIGHT_SHOULDER to RIGHT_ELBOW
    (13, 15),  # LEFT_ELBOW to LEFT_WRIST
    (14, 16),  # RIGHT_ELBOW to RIGHT_WRIST
]

# YOLO configuration
PERSON_CLASS_ID = 0

# Default ROI configuration
DEFAULT_ROIS = [
    {"name": "Workstation_1", "rect": (110, 70, 200, 300), "color": (0, 255, 0)},
    {"name": "Workstation_2", "rect": (620, 110, 175, 200), "color": (255, 0, 0)},
    {"name": "Workstation_3", "rect": (440, 80, 175, 220), "color": (0, 0, 255)},
]

# Pose analysis configuration
LAPTOP_POSE_ANGLE_RANGE = (70, 160)  # Min and max angles for laptop work pose
POSE_BUFFER_SIZE = 10
POSE_CONFIDENCE_THRESHOLD = 6  # Number of positive poses in buffer to confirm working

# Functionality modes
FUNCTIONALITY_DETECTION_ONLY = 0  # Only person detection and time tracking
FUNCTIONALITY_FULL_POSE = 1       # Full pose detection and analysis