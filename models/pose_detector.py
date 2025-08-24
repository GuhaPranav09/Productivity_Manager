import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import os
import urllib.request
from config.settings import MEDIAPIPE_MODEL_URL, MEDIAPIPE_MODEL_PATH


class PoseDetector:
    """MediaPipe-based pose detection class"""
    
    def __init__(self):
        """Initialize MediaPipe pose detector"""
        self._download_model_if_needed()
        self._initialize_pose_detector()
    
    def _download_model_if_needed(self):
        """Download MediaPipe model if not present"""
        if not os.path.exists(MEDIAPIPE_MODEL_PATH):
            print(f"MediaPipe model not found at: {MEDIAPIPE_MODEL_PATH}")
            print("Downloading BlazePose model...")
            try:
                # Ensure the directory exists
                os.makedirs(os.path.dirname(MEDIAPIPE_MODEL_PATH), exist_ok=True)
                urllib.request.urlretrieve(MEDIAPIPE_MODEL_URL, MEDIAPIPE_MODEL_PATH)
                print(f"Downloaded BlazePose model to: {MEDIAPIPE_MODEL_PATH}")
            except Exception as e:
                print(f"Error downloading model: {e}")
                raise
        else:
            print(f"Using existing MediaPipe model from: {MEDIAPIPE_MODEL_PATH}")
    
    def _initialize_pose_detector(self):
        """Initialize MediaPipe pose detector"""
        print("Initializing MediaPipe Pose...")
        base_options = python.BaseOptions(model_asset_path=MEDIAPIPE_MODEL_PATH)
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            output_segmentation_masks=False,
            running_mode=vision.RunningMode.IMAGE,
            num_poses=1
        )
        self.pose_detector = vision.PoseLandmarker.create_from_options(options)
        
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        print("MediaPipe Pose initialized successfully!")
    
    def extract_crop(self, frame, bbox):
        """
        Extract crop from frame based on bounding box
        
        Args:
            frame: Input frame
            bbox: Bounding box [x1, y1, x2, y2]
            
        Returns:
            numpy.ndarray: Cropped image
        """
        x1, y1, x2, y2 = [int(coord) for coord in bbox]
        height, width = frame.shape[:2]
        
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(width, x2)
        y2 = min(height, y2)
        
        # Check for valid crop dimensions
        if x2 <= x1 or y2 <= y1:
            return np.array([])
        
        return frame[y1:y2, x1:x2]
    
    def detect_pose(self, crop):
        """
        Process pose detection on a cropped image
        
        Args:
            crop: Cropped image containing person
            
        Returns:
            tuple: (pose_results, pose_landmarks)
        """
        if crop.size == 0:
            return None, None
        
        try:
            # Convert BGR to RGB
            rgb_crop = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_crop)

            result = self.pose_detector.detect(mp_image)

            if result.pose_landmarks:
                return result, result.pose_landmarks[0]
            else:
                return result, None
                
        except Exception as e:
            print(f"BlazePose error: {e}")
            return None, None
    
    def __del__(self):
        """Cleanup MediaPipe resources"""
        if hasattr(self, 'pose_detector'):
            self.pose_detector.close()