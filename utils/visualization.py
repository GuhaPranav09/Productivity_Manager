import cv2
from config.settings import TARGET_LANDMARKS, TARGET_CONNECTIONS


class Visualizer:
    """Visualization utilities for drawing poses, ROIs, and annotations"""
    
    def draw_pose_on_frame(self, frame, pose_landmarks, bbox, person_id):
        """
        Draw only selected pose landmarks on the original frame
        
        Args:
            frame: Original frame
            pose_landmarks: MediaPipe pose landmarks
            bbox: Bounding box [x1, y1, x2, y2]
            person_id: Person identifier
            
        Returns:
            Frame with pose drawn
        """
        if pose_landmarks is None:
            return frame
        
        try:
            x1, y1, x2, y2 = [int(coord) for coord in bbox]
            crop_width = x2 - x1
            crop_height = y2 - y1
            
            # Draw only target landmarks
            for landmark_name, landmark_idx in TARGET_LANDMARKS.items():
                if landmark_idx < len(pose_landmarks):
                    landmark = pose_landmarks[landmark_idx]
                    
                    x = int(x1 + landmark.x * crop_width)
                    y = int(y1 + landmark.y * crop_height)
                    
                    frame_height, frame_width = frame.shape[:2]
                    if 0 <= x < frame_width and 0 <= y < frame_height:
                        if 'SHOULDER' in landmark_name:
                            color = (0, 255, 0)  # Green for shoulders
                        elif 'ELBOW' in landmark_name:
                            color = (255, 0, 0)  # Blue for elbows
                        elif 'WRIST' in landmark_name:
                            color = (0, 0, 255)  # Red for wrists
                        else:
                            color = (0, 255, 255)  # Yellow for others
                        
                        cv2.circle(frame, (x, y), 5, color, -1)
            
            # Draw connections
            for connection in TARGET_CONNECTIONS:
                start_idx = connection[0]
                end_idx = connection[1]
                
                if (start_idx < len(pose_landmarks) and 
                    end_idx < len(pose_landmarks)):
                    
                    start_landmark = pose_landmarks[start_idx]
                    end_landmark = pose_landmarks[end_idx]
                    
                    start_x = int(x1 + start_landmark.x * crop_width)
                    start_y = int(y1 + start_landmark.y * crop_height)
                    end_x = int(x1 + end_landmark.x * crop_width)
                    end_y = int(y1 + end_landmark.y * crop_height)
                    
                    frame_height, frame_width = frame.shape[:2]
                    if (0 <= start_x < frame_width and 0 <= start_y < frame_height and
                        0 <= end_x < frame_width and 0 <= end_y < frame_height):
                        cv2.line(frame, (start_x, start_y), (end_x, end_y), (0, 255, 0), 2)
        
        except Exception as e:
            print(f"Error drawing pose: {e}")
        
        return frame
    
    def draw_rois(self, frame, rois, occupation_status):
        """
        Draw ROIs on frame
        
        Args:
            frame: Input frame
            rois: List of ROI dictionaries
            occupation_status: Dictionary of ROI occupation status
            
        Returns:
            Frame with ROIs drawn
        """
        for roi in rois:
            x, y, w, h = roi["rect"]
            color = roi["color"]
            name = roi["name"]
            center = roi["center"]
            
            thickness = 3 if occupation_status.get(name, False) else 2
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, thickness)
            
            cv2.circle(frame, center, 5, color, -1)
            cv2.circle(frame, center, 8, (255, 255, 255), 2)
            
            label_pos = (x, y - 10 if y > 20 else y + h + 20)
            cv2.putText(frame, name, label_pos, cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, color, 2)
        
        return frame
    
    def draw_person_detections(self, frame, detections):
        """
        Draw person detection boxes and labels
        
        Args:
            frame: Input frame
            detections: List of filtered detections
            
        Returns:
            Frame with detections drawn
        """
        for i, detection in enumerate(detections):
            bbox = detection['bbox']
            center = detection['center']
            confidence = detection['confidence']
            
            x1, y1, x2, y2 = [int(coord) for coord in bbox]
            person_id = i + 1
            
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 255), 2)  # Magenta box
            
            cv2.circle(frame, center, 6, (255, 0, 255), -1)  # Magenta center
            cv2.circle(frame, center, 10, (255, 255, 255), 1)  # White border
            
            person_label = f"Person {person_id} ({confidence:.2f})"
            label_pos = (x1, y1 - 10 if y1 > 20 else y2 + 20)
            cv2.putText(frame, person_label, label_pos, cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (255, 0, 255), 2)
        
        return frame
    
    def draw_time_annotations(self, frame, rois, time_tracker, current_time):
        """
        Draw time annotations in the top right corner
        
        Args:
            frame: Input frame
            rois: List of ROI dictionaries
            time_tracker: TimeTracker instance
            current_time: Current timestamp
            
        Returns:
            Frame with time annotations
        """
        height, width = frame.shape[:2]
        
        start_x = 10
        start_y = 30
        line_height = 25
        
        overlay = frame.copy()
        cv2.rectangle(overlay, (start_x - 10, start_y - 20), 
                     (start_x + 300, start_y + len(rois) * line_height + 10), 
                     (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        cv2.putText(frame, "Workstation Occupation Times:", 
                   (start_x, start_y), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.6, (255, 255, 255), 1)
        
        # Draw time for each ROI
        for i, roi in enumerate(rois):
            roi_name = roi["name"]
            total_time = time_tracker.get_current_occupation_time(roi_name, current_time)
            time_str = time_tracker.format_time_duration(total_time)
            
            color = roi["color"]
            
            status = "OCCUPIED" if time_tracker.roi_occupation_status.get(roi_name, False) else "EMPTY"
            status_color = (0, 255, 0) if status == "OCCUPIED" else (128, 128, 128)
            
            y_pos = start_y + (i + 1) * line_height + 5
            
            text = f"{roi_name}: {time_str}"
            cv2.putText(frame, text, (start_x, y_pos), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            
            status_x = start_x + 200
            cv2.putText(frame, f"[{status}]", (status_x, y_pos), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, status_color, 1)
        
        return frame