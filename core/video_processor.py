import cv2
from collections import deque

from models.yolo_detector import YOLODetector
from models.pose_detector import PoseDetector
from processors.roi_processor import ROIProcessor
from processors.time_tracker import TimeTracker
from utils.visualization import Visualizer
from utils.pose_analysis import PoseAnalyzer
from config.settings import POSE_BUFFER_SIZE, POSE_CONFIDENCE_THRESHOLD


class VideoProcessor:
    """Main video processing class that combines all components"""
    
    def __init__(self, model_name='yolo11n.pt'):
        """Initialize all components"""
        self.yolo_detector = YOLODetector(model_name)
        self.pose_detector = PoseDetector()
        self.roi_processor = ROIProcessor()
        self.time_tracker = TimeTracker()
        self.visualizer = Visualizer()
        self.pose_analyzer = PoseAnalyzer()
        
        self.pose_buffer = {}
    
    def process_video_with_yolo_roi(self, input_path, rois, output_path, confidence_threshold=0.5):
        """
        Process video with YOLOv11 person detection, pose estimation, filtered by ROIs and time tracking
        
        Args:
            input_path (str): Path to input video file
            rois: List of ROI dictionaries
            output_path (str): Path to output video file
            confidence_threshold (float): Minimum confidence for detections
        """
        cap = cv2.VideoCapture(input_path)
        
        if not cap.isOpened():
            print(f"Error: Could not open video file {input_path}")
            return
        
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video properties: {width}x{height}, {fps} FPS, {total_frames} frames")
        
        # Calculate centers and initialize tracking
        rois = self.roi_processor.calculate_roi_centers(rois)
        self.time_tracker.initialize_time_tracking(rois)
        
        # Initialize pose buffers
        for roi in rois:
            roi_name = roi["name"]
            self.pose_buffer[roi_name] = deque(maxlen=POSE_BUFFER_SIZE)
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        if not out.isOpened():
            print(f"Error: Could not create output video file {output_path}")
            cap.release()
            return
        
        frame_count = 0
        
        print("Processing video with YOLOv11 person detection, pose estimation, and time tracking...")
        print("=" * 60)
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("Reached end of video or error reading frame")
                break
            
            current_time = self.time_tracker.frame_start_time + (frame_count / fps)
            
            try:
                # YOLO detection
                detections = self.yolo_detector.detect_persons(frame, confidence_threshold)
                
                # Filter by ROI
                filtered_detections = self.roi_processor.filter_detections_by_roi(detections, rois)
                
                # Process pose detection and determine working state
                current_occupations = set()
                for detection in filtered_detections:
                    roi_name = detection['roi']['name']
                    bbox = detection['bbox']
                    crop = self.pose_detector.extract_crop(frame, bbox)

                    if crop.size > 0:
                        pose_results, pose_landmarks = self.pose_detector.detect_pose(crop)
                        if pose_landmarks:
                            is_typing = self.pose_analyzer.is_working_on_laptop_pose(pose_landmarks)
                            self.pose_buffer[roi_name].append(is_typing)
                            if sum(self.pose_buffer[roi_name]) > POSE_CONFIDENCE_THRESHOLD:
                                current_occupations.add(roi_name)
                
                # Update time tracking
                self.time_tracker.update_roi_occupation_time(current_occupations, current_time)
                
                # Create annotated frame
                frame_with_annotations = self._draw_complete_frame(
                    frame, filtered_detections, rois, current_time, frame_count
                )
                
                out.write(frame_with_annotations)
                frame_count += 1
                
                # Show progress
                if frame_count % 30 == 0:
                    progress = (frame_count / total_frames) * 100
                    people_count = len(filtered_detections)
                    print(f"Progress: {progress:.1f}% ({frame_count}/{total_frames} frames) - People in ROIs: {people_count}")
                
            except Exception as e:
                print(f"Error processing frame {frame_count}: {e}")
                frame_count += 1
                continue
        
        # Finalize time tracking
        self.time_tracker.finalize_occupation_times(fps, frame_count)
        
        # Close pose data logging
        self.pose_analyzer.close_logging()
        
        cap.release()
        out.release()
        cv2.destroyAllWindows()
        
        # Print final results
        self.time_tracker.print_final_times(rois)
        print(f"\nVideo processing complete! Output saved to: {output_path}")
        print("Check the logs/ directory for detailed pose data.")
    
    def preview_yolo_roi(self, input_path, rois, confidence_threshold=0.5):
        """
        Preview the first frame with YOLO detections, poses, and ROIs
        
        Args:
            input_path (str): Path to input video
            rois: List of ROI dictionaries
            confidence_threshold (float): Minimum confidence for detections
        """
        cap = cv2.VideoCapture(input_path)
        ret, frame = cap.read()
        
        if ret:
            rois = self.roi_processor.calculate_roi_centers(rois)
            self.time_tracker.initialize_time_tracking(rois)
            
            detections = self.yolo_detector.detect_persons(frame, confidence_threshold)
            filtered_detections = self.roi_processor.filter_detections_by_roi(detections, rois)
            
            frame_with_annotations = self._draw_complete_frame(
                frame, filtered_detections, rois, 0, 0
            )
            
            height, width = frame_with_annotations.shape[:2]
            if width > 1200 or height > 800:
                scale = min(1200/width, 800/height)
                new_width = int(width * scale)
                new_height = int(height * scale)
                frame_with_annotations = cv2.resize(frame_with_annotations, (new_width, new_height))
            
            cv2.imshow('YOLO + ROI + Pose Preview - Press any key to continue', frame_with_annotations)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        
        cap.release()
    
    def _draw_complete_frame(self, frame, detections, rois, current_time, frame_count):
        """
        Draw complete frame with ROIs, detections, poses, and annotations
        
        Args:
            frame: Input frame
            detections: Filtered detection results
            rois: List of ROI dictionaries
            current_time: Current timestamp
            frame_count: Current frame number
            
        Returns:
            Frame with all annotations
        """
        output_frame = frame.copy()
        
        # Draw ROIs
        output_frame = self.visualizer.draw_rois(
            output_frame, rois, self.time_tracker.roi_occupation_status
        )
        
        # Draw person detections
        output_frame = self.visualizer.draw_person_detections(output_frame, detections)
        
        # Process and draw poses
        for i, detection in enumerate(detections):
            bbox = detection['bbox']
            roi = detection['roi']
            person_id = i + 1
            
            crop = self.pose_detector.extract_crop(frame, bbox)
            if crop.size > 0:
                pose_results, pose_landmarks = self.pose_detector.detect_pose(crop)
                
                if pose_landmarks:
                    # Draw pose
                    output_frame = self.visualizer.draw_pose_on_frame(
                        output_frame, pose_landmarks, bbox, person_id
                    )
                    
                    # Print pose data
                    self.pose_analyzer.print_pose_data(
                        person_id, roi['name'], pose_landmarks, frame_count
                    )
                else:
                    print(f"Frame {frame_count}: Person {person_id} in {roi['name']} - No pose detected")
        
        # Draw time annotations
        output_frame = self.visualizer.draw_time_annotations(
            output_frame, rois, self.time_tracker, current_time
        )
        
        return output_frame