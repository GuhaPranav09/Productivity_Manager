#!/usr/bin/env python3
"""
Main entry point for the pose detection system.
Provides the exact same functionality as the original get_pose.py file.
"""

from core.video_processor import VideoProcessor
from config.settings import DEFAULT_ROIS, FUNCTIONALITY_DETECTION_ONLY, FUNCTIONALITY_FULL_POSE


def main():
    """Main function to run the pose detection system"""
    # Configuration
    input_video = "data/input/resized_video.mp4"  # Change this to your input video path
    output_video = "data/output/video_output_only_occupancy.mp4"  # Output video path
    
    # Functionality parameter:
    # 0 = FUNCTIONALITY_DETECTION_ONLY: Only person detection and time tracking (no pose analysis)
    # 1 = FUNCTIONALITY_FULL_POSE: Full pose detection and analysis (default behavior)
    functionality = FUNCTIONALITY_FULL_POSE  # Change this to 0 for detection-only mode
    
    # Use predefined ROIs from config
    predefined_rois = DEFAULT_ROIS
    
    try:
        # Initialize the video processor with functionality parameter
        processor = VideoProcessor(functionality=functionality)
        
        # Print mode information
        if functionality == FUNCTIONALITY_DETECTION_ONLY:
            print("=" * 60)
            print("RUNNING IN DETECTION-ONLY MODE")
            print("- Pose detection and analysis: DISABLED")
            print("- Person detection and time tracking: ENABLED")
            print("- Time tracking based on: Person presence in ROI")
            print("- Pose data logging: DISABLED")
            print("=" * 60)
        else:
            print("=" * 60)
            print("RUNNING IN FULL POSE ANALYSIS MODE")
            print("- Pose detection and analysis: ENABLED")
            print("- Person detection and time tracking: ENABLED")
            print("- Time tracking based on: Working pose detection")
            print("- Pose data logging: ENABLED")
            print("=" * 60)
        
        # Preview first frame
        print("Showing preview...")
        processor.preview_yolo_roi(input_video, predefined_rois, confidence_threshold=0.35)
        
        # Process the complete video
        processor.process_video_with_yolo_roi(
            input_video, predefined_rois, output_video, confidence_threshold=0.35
        )
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure you have all required packages installed:")
        print("pip install -r requirements.txt")


if __name__ == "__main__":
    main()