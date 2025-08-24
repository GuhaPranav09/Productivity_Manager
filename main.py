#!/usr/bin/env python3
"""
Main entry point for the pose detection system.
Provides the exact same functionality as the original get_pose.py file.
"""

from core.video_processor import VideoProcessor
from config.settings import DEFAULT_ROIS


def main():
    """Main function to run the pose detection system"""
    # Configuration
    input_video = "data/input/resized_video.mp4"  # Change this to your input video path
    output_video = "data/output/video_output.mp4"  # Output video path
    
    # Use predefined ROIs from config
    predefined_rois = DEFAULT_ROIS
    
    try:
        # Initialize the video processor (uses default yolo11n.pt from models_data/)
        processor = VideoProcessor()  # Will use models from models_data/ directory
        
        # Preview first frame
        print("Showing YOLO + ROI + Pose preview...")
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