import os
from ultralytics import YOLO
from config.settings import PERSON_CLASS_ID, YOLO_MODEL_PATH, YOLO_MODEL_NAME


class YOLODetector:
    """YOLO-based person detection class"""
    
    def __init__(self, model_name=None):
        """
        Initialize YOLO model
        
        Args:
            model_name (str): YOLO model name (optional, uses config default)
        """
        if model_name is None:
            model_path = YOLO_MODEL_PATH
            model_name = YOLO_MODEL_NAME
        else:
            # If custom model name provided, still use models_data directory
            from config.settings import MODELS_DATA_DIR
            model_path = os.path.join(MODELS_DATA_DIR, model_name)
        
        print("Loading YOLOv11 model...")
        
        # Check if model exists locally first
        if os.path.exists(model_path):
            print(f"Loading existing model from: {model_path}")
            self.model = YOLO(model_path)
        else:
            print(f"Model not found locally. Downloading {model_name}...")
            # Download to the models_data directory
            self.model = YOLO(model_name)
            # Move the downloaded model to our models_data directory
            if hasattr(self.model, 'ckpt_path') and os.path.exists(self.model.ckpt_path):
                import shutil
                shutil.move(self.model.ckpt_path, model_path)
                print(f"Model saved to: {model_path}")
                # Reload from the new location
                self.model = YOLO(model_path)
        
        self.person_class_id = PERSON_CLASS_ID
        print(f"YOLOv11 model '{model_name}' loaded successfully!")
    
    def detect_persons(self, frame, confidence_threshold=0.5):
        """
        Detect persons in frame using YOLO
        
        Args:
            frame: Input frame
            confidence_threshold (float): Minimum confidence for detections
            
        Returns:
            list: List of person detections [x1, y1, x2, y2, confidence, class_id]
        """
        results = self.model(frame, conf=confidence_threshold, 
                           classes=[self.person_class_id], verbose=False)
        
        detections = []
        if len(results[0].boxes) > 0:
            boxes = results[0].boxes.data.cpu().numpy()
            detections = boxes
        
        return detections