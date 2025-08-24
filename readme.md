How to Use

Install dependencies:
bashpip install -r requirements.txt

Run the system (same as before):
bashpython main.py

Customize ROIs by editing config/settings.py
Add new features by extending the appropriate modules

🔧 Module Breakdown

main.py: Entry point with the same interface as your original script
config/settings.py: All constants and configuration parameters
models/: YOLO and MediaPipe model wrappers
processors/: ROI processing and time tracking logic
utils/: Helper functions for geometry, visualization, and pose analysis
core/video_processor.py: Main orchestrator that combines all components