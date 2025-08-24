import math
import os
from datetime import datetime
from config.settings import TARGET_LANDMARKS, LAPTOP_POSE_ANGLE_RANGE


class PoseAnalyzer:
    """Pose analysis utilities"""
    
    def __init__(self):
        """Initialize pose analyzer with logging setup"""
        self.log_file = None
        self.setup_logging()
    
    def setup_logging(self):
        """Setup pose data logging to file"""
        # Create logs directory if it doesn't exist
        logs_dir = "logs"
        os.makedirs(logs_dir, exist_ok=True)
        
        # Create log file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"pose_data_{timestamp}.log"
        log_path = os.path.join(logs_dir, log_filename)
        
        try:
            self.log_file = open(log_path, 'w', encoding='utf-8')
            
            # Write header to log file
            header = f"Pose Detection Log - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            header += "=" * 80 + "\n"
            header += "Format: Frame [frame_number]: Person [person_id] in [roi_name] - Pose data: [x,y,z,vis for each landmark]\n"
            header += f"Landmarks tracked: {', '.join(TARGET_LANDMARKS.keys())}\n"
            header += "=" * 80 + "\n\n"
            
            self.log_file.write(header)
            self.log_file.flush()
            
            print(f"Pose data logging initialized: {log_path}")
            
        except Exception as e:
            print(f"Warning: Could not initialize pose logging: {e}")
            self.log_file = None
    
    def log_message(self, message):
        """Write message to both console and log file"""
        print(message)
        if self.log_file:
            try:
                self.log_file.write(message + "\n")
                self.log_file.flush()
            except Exception as e:
                print(f"Warning: Could not write to log file: {e}")
    
    def close_logging(self):
        """Close the log file"""
        if self.log_file:
            try:
                footer = f"\n" + "=" * 80 + "\n"
                footer += f"Pose detection log ended - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                footer += "=" * 80 + "\n"
                self.log_file.write(footer)
                self.log_file.close()
                print("Pose data logging closed.")
            except Exception as e:
                print(f"Warning: Error closing log file: {e}")
            finally:
                self.log_file = None

    def calculate_angle(self, a, b, c):
        """
        Calculates the angle at point b given three points a, b, and c.
        Points are objects with x, y coordinates.
        """
        try:
            ab = [a.x - b.x, a.y - b.y]
            cb = [c.x - b.x, c.y - b.y]

            dot_product = ab[0]*cb[0] + ab[1]*cb[1]
            ab_magnitude = math.hypot(ab[0], ab[1])
            cb_magnitude = math.hypot(cb[0], cb[1])

            if ab_magnitude == 0 or cb_magnitude == 0:
                return 0

            cosine_angle = dot_product / (ab_magnitude * cb_magnitude)
            angle_rad = math.acos(max(min(cosine_angle, 1.0), -1.0))  # Clamp to avoid NaNs
            angle_deg = math.degrees(angle_rad)
            return angle_deg

        except Exception as e:
            print(f"Error calculating angle: {e}")
            return 0

    def is_working_on_laptop_pose(self, pose_landmarks):
        """
        Detect if a person is working on a laptop by checking elbow angles.
        Reasonable angles for typing are assumed to be between 70 and 120 degrees.
        """
        try:
            lm = pose_landmarks
            required_ids = [11, 12, 13, 14, 15, 16]  # shoulders, elbows, wrists

            if any(i >= len(lm) or lm[i].visibility < 0 for i in required_ids):
                return False

            # Calculate elbow angles
            left_elbow_angle = self.calculate_angle(lm[11], lm[13], lm[15])  # left shoulder, elbow, wrist
            right_elbow_angle = self.calculate_angle(lm[12], lm[14], lm[16]) # right shoulder, elbow, wrist

            # Check if both arms are bent at a "typing" angle
            min_angle, max_angle = LAPTOP_POSE_ANGLE_RANGE
            left_ok = (min_angle <= left_elbow_angle <= max_angle)
            right_ok = (min_angle <= right_elbow_angle <= max_angle)

            return left_ok and right_ok

        except Exception as e:
            print(f"Error in working-on-laptop pose detection: {e}")
            return False
    
    def print_pose_data(self, person_id, roi_name, pose_landmarks, frame_count):
        """
        Print detailed pose data for selected landmarks only and log to file
        
        Args:
            person_id: Person identifier
            roi_name: ROI name where person is detected
            pose_landmarks: MediaPipe pose landmarks
            frame_count: Current frame number
        """
        if pose_landmarks is None:
            message = f"Frame {frame_count}: Person {person_id} in {roi_name} - No pose detected"
            self.log_message(message)
            return
        
        try:
            landmarks = pose_landmarks
            
            pose_data = []
            
            for landmark_name, landmark_idx in TARGET_LANDMARKS.items():
                if landmark_idx < len(landmarks):
                    landmark = landmarks[landmark_idx]
                    x = round(landmark.x, 3)
                    y = round(landmark.y, 3)
                    z = round(landmark.z, 3)
                    visibility = round(landmark.visibility, 3)
                    
                    pose_data.extend([x, y, z, visibility])
            
            pose_data_str = ','.join(map(str, pose_data))
            
            # Print and log pose data for every frame
            message = f"Frame {frame_count}: Person {person_id} in {roi_name} - Pose data: {pose_data_str}"
            self.log_message(message)
            
            # Print and log detailed breakdown every 50 frames
            if frame_count % 50 == 0:
                detail_message = f"  Detailed breakdown for Frame {frame_count}:"
                self.log_message(detail_message)
                
                for landmark_name, landmark_idx in TARGET_LANDMARKS.items():
                    if landmark_idx < len(landmarks):
                        landmark = landmarks[landmark_idx]
                        landmark_detail = f"    {landmark_name}: x={landmark.x:.3f}, y={landmark.y:.3f}, z={landmark.z:.3f}, vis={landmark.visibility:.3f}"
                        self.log_message(landmark_detail)
                
                separator = "-" * 60
                self.log_message(separator)
        
        except Exception as e:
            error_message = f"Error printing pose data: {e}"
            self.log_message(error_message)
    
    def __del__(self):
        """Cleanup: Close log file when analyzer is destroyed"""
        self.close_logging()