import time


class TimeTracker:
    """Time tracking for ROI occupation"""
    
    def __init__(self):
        self.roi_occupation_status = {}
        self.roi_total_time = {}
        self.roi_start_time = {}
        self.frame_start_time = None
    
    def initialize_time_tracking(self, rois):
        """
        Initialize time tracking for all ROIs
        
        Args:
            rois: List of ROI dictionaries
        """
        self.frame_start_time = time.time()
        for roi in rois:
            roi_name = roi["name"]
            self.roi_occupation_status[roi_name] = False
            self.roi_total_time[roi_name] = 0.0
            self.roi_start_time[roi_name] = None
    
    def update_roi_occupation_time(self, current_occupations, current_time):
        """
        Update occupation time for each ROI based on current detections
        
        Args:
            current_occupations: Set of currently occupied ROI names
            current_time: Current timestamp
        """
        for roi_name in self.roi_occupation_status.keys():
            was_occupied = self.roi_occupation_status[roi_name]
            is_occupied = roi_name in current_occupations
            
            # Entered
            if is_occupied and not was_occupied:
                self.roi_start_time[roi_name] = current_time
                self.roi_occupation_status[roi_name] = True
            
            # Left
            elif not is_occupied and was_occupied:
                if self.roi_start_time[roi_name] is not None:
                    occupation_duration = current_time - self.roi_start_time[roi_name]
                    self.roi_total_time[roi_name] += occupation_duration
                self.roi_occupation_status[roi_name] = False
                self.roi_start_time[roi_name] = None
            
            elif is_occupied and was_occupied:
                pass
    
    def get_current_occupation_time(self, roi_name, current_time):
        """
        Get total occupation time including current session if ROI is occupied
        
        Args:
            roi_name: Name of the ROI
            current_time: Current timestamp
            
        Returns:
            float: Total occupation time in seconds
        """
        total_time = self.roi_total_time[roi_name]
        
        # Add current session time
        if self.roi_occupation_status[roi_name] and self.roi_start_time[roi_name] is not None:
            current_session_time = current_time - self.roi_start_time[roi_name]
            total_time += current_session_time
            
        return total_time
    
    def format_time_duration(self, seconds):
        """
        Format time duration into readable format
        
        Args:
            seconds: Time duration in seconds
            
        Returns:
            str: Formatted time string
        """
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            remaining_seconds = seconds % 60
            return f"{minutes}m {remaining_seconds:.1f}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            remaining_seconds = seconds % 60
            return f"{hours}h {minutes}m {remaining_seconds:.1f}s"
    
    def finalize_occupation_times(self, fps, frame_count):
        """
        Finalize occupation times at the end of processing
        
        Args:
            fps: Video frames per second
            frame_count: Total number of frames processed
        """
        final_time = self.frame_start_time + (frame_count / fps)
        for roi_name in self.roi_occupation_status.keys():
            if self.roi_occupation_status[roi_name] and self.roi_start_time[roi_name] is not None:
                occupation_duration = final_time - self.roi_start_time[roi_name]
                self.roi_total_time[roi_name] += occupation_duration
    
    def print_final_times(self, rois):
        """
        Print final occupation times for all ROIs
        
        Args:
            rois: List of ROI dictionaries
        """
        print("\n" + "=" * 60)
        print("=== Final Workstation Occupation Times ===")
        for roi in rois:
            roi_name = roi["name"]
            total_time = self.roi_total_time[roi_name]
            time_str = self.format_time_duration(total_time)
            print(f"{roi_name}: {time_str}")