import os
from datetime import datetime


class OccupancyLogger:
    """Logger for occupancy data when pose detection is disabled"""
    
    def __init__(self):
        """Initialize occupancy logger with file setup"""
        self.log_file = None
        self.setup_logging()
    
    def setup_logging(self):
        """Setup occupancy logging to file"""
        # Create logs directory if it doesn't exist
        logs_dir = "logs"
        os.makedirs(logs_dir, exist_ok=True)
        
        # Create log file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"occupancy_data_{timestamp}.log"
        log_path = os.path.join(logs_dir, log_filename)
        
        try:
            self.log_file = open(log_path, 'w', encoding='utf-8')
            
            # Write header to log file
            header = f"Occupancy Detection Log - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            header += "=" * 80 + "\n"
            header += "Mode: Detection Only (No Pose Analysis)\n"
            header += "Format: Frame [frame_number]: [roi_name] - [status] - People detected: [count]\n"
            header += "=" * 80 + "\n\n"
            
            self.log_file.write(header)
            self.log_file.flush()
            
            print(f"Occupancy logging initialized: {log_path}")
            
        except Exception as e:
            print(f"Warning: Could not initialize occupancy logging: {e}")
            self.log_file = None
    
    def log_frame_occupancy(self, frame_count, rois, filtered_detections, current_occupations):
        """
        Log occupancy information for the current frame
        
        Args:
            frame_count: Current frame number
            rois: List of ROI dictionaries
            filtered_detections: List of person detections in ROIs
            current_occupations: Set of currently occupied ROI names
        """
        try:
            # Count people per ROI
            roi_people_count = {}
            for roi in rois:
                roi_people_count[roi['name']] = 0
            
            for detection in filtered_detections:
                roi_name = detection['roi']['name']
                roi_people_count[roi_name] += 1
            
            # Log each ROI's status
            for roi in rois:
                roi_name = roi['name']
                people_count = roi_people_count[roi_name]
                status = "OCCUPIED" if roi_name in current_occupations else "EMPTY"
                
                message = f"Frame {frame_count}: {roi_name} - {status} - People detected: {people_count}"
                
                # Print to console (every 30 frames to avoid spam)
                if frame_count % 30 == 0 or people_count > 0:
                    print(message)
                
                # Always log to file
                if self.log_file:
                    self.log_file.write(message + "\n")
            
            # Flush every 10 frames to ensure data is written
            if self.log_file and frame_count % 10 == 0:
                self.log_file.flush()
                
        except Exception as e:
            print(f"Warning: Error logging occupancy data: {e}")
    
    def log_occupancy_change(self, roi_name, status, frame_count, current_time):
        """
        Log when occupancy status changes for a ROI
        
        Args:
            roi_name: Name of the ROI
            status: "ENTERED" or "LEFT"
            frame_count: Current frame number
            current_time: Current timestamp
        """
        try:
            timestamp_str = datetime.fromtimestamp(current_time).strftime('%H:%M:%S')
            message = f"Frame {frame_count} ({timestamp_str}): {roi_name} - {status}"
            
            print(message)
            if self.log_file:
                self.log_file.write(message + "\n")
                self.log_file.flush()
                
        except Exception as e:
            print(f"Warning: Error logging occupancy change: {e}")
    
    def log_final_summary(self, rois, time_tracker):
        """
        Log final occupancy summary
        
        Args:
            rois: List of ROI dictionaries
            time_tracker: TimeTracker instance
        """
        try:
            summary = "\n" + "=" * 80 + "\n"
            summary += "FINAL OCCUPANCY SUMMARY\n"
            summary += "=" * 80 + "\n"
            
            for roi in rois:
                roi_name = roi["name"]
                total_time = time_tracker.roi_total_time[roi_name]
                time_str = time_tracker.format_time_duration(total_time)
                summary += f"{roi_name}: {time_str}\n"
            
            summary += "=" * 80 + "\n"
            summary += f"Log ended: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            summary += "=" * 80 + "\n"
            
            print(summary)
            if self.log_file:
                self.log_file.write(summary)
                self.log_file.flush()
                
        except Exception as e:
            print(f"Warning: Error logging final summary: {e}")
    
    def close_logging(self):
        """Close the log file"""
        if self.log_file:
            try:
                footer = f"\n" + "=" * 80 + "\n"
                footer += f"Occupancy detection log ended - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                footer += "=" * 80 + "\n"
                self.log_file.write(footer)
                self.log_file.close()
                print("Occupancy logging closed.")
            except Exception as e:
                print(f"Warning: Error closing log file: {e}")
            finally:
                self.log_file = None
    
    def __del__(self):
        """Cleanup: Close log file when logger is destroyed"""
        self.close_logging()