from utils.geometry import get_detection_center, point_in_roi
from config.settings import PERSON_CLASS_ID


class ROIProcessor:
    """ROI-based processing for filtering detections"""
    
    def __init__(self):
        self.person_class_id = PERSON_CLASS_ID
    
    def filter_detections_by_roi(self, detections, rois):
        """
        Filter person detections to only include those with centers in ROIs
        
        Args:
            detections: YOLO detection results
            rois: List of ROI dictionaries
            
        Returns:
            list: Filtered detections with ROI information
        """
        filtered_detections = []
        
        for detection in detections:
            bbox = detection[:4]  # [x1, y1, x2, y2]
            confidence = detection[4]
            class_id = int(detection[5])
            
            # Only People
            if class_id == self.person_class_id:
                center = get_detection_center(bbox)
                
                # Check if center falls in any ROI
                for roi in rois:
                    if point_in_roi(center, roi["rect"]):
                        filtered_detections.append({
                            'bbox': bbox,
                            'center': center,
                            'confidence': confidence,
                            'roi': roi,
                            'class_id': class_id
                        })
                        break
        
        return filtered_detections
    
    def calculate_roi_centers(self, rois):
        """
        Calculate centers for all ROIs
        
        Args:
            rois: List of ROI dictionaries
            
        Returns:
            list: ROIs with calculated centers
        """
        for roi in rois:
            x, y, w, h = roi["rect"]
            roi["center"] = (x + w // 2, y + h // 2)
        return rois