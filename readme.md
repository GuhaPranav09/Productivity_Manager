# 🎯 Pose Detection & Occupancy Tracking System

A comprehensive computer vision system that combines YOLO person detection with MediaPipe pose estimation to track people in defined regions of interest (ROIs) and analyze their work patterns. Perfect for workplace analytics, productivity monitoring, and ergonomic studies.

## 🚀 Features

- **Dual Functionality Modes**:
  - **Detection Only** (`functionality=0`): Fast person detection and occupancy tracking
  - **Full Pose Analysis** (`functionality=1`): Advanced pose detection with work posture analysis
- **Smart ROI Processing**: Filter detections to specific workstation areas
- **Real-time Time Tracking**: Monitor occupation duration for each workstation
- **MySQL Integration**: Store final occupancy timings in structured database
- **Comprehensive Logging**: Detailed logs for both modes
- **Live Visualization**: Real-time annotations with pose landmarks and statistics

## 🏗️ System Architecture

```
Productivity_Manager/
├── main.py                 # Entry point
├── setup.py               # Automatic model downloader
├── config/
│   ├── settings.py        # Configuration parameters
│   └── mysql_config.json  # Database credentials
├── models/
│   ├── yolo_detector.py   # YOLOv11 person detection
│   └── pose_detector.py   # MediaPipe pose estimation
├── models_data/           # Auto-downloaded models
│   ├── yolo11n.pt         # YOLO model
│   └── pose_landmarker_full.task  # MediaPipe model
├── processors/
│   ├── roi_processor.py   # ROI filtering logic
│   └── time_tracker.py    # Occupation time tracking
├── utils/
│   ├── geometry.py        # Geometric calculations
│   ├── visualization.py   # Drawing and annotations
│   ├── pose_analysis.py   # Pose analysis algorithms
│   ├── occupancy_logger.py # File logging for occupancy
│   └── mysql_logger.py    # MySQL database integration
├── core/
│   └── video_processor.py # Main processing orchestrator
└── logs/                  # Auto-generated log files
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- MySQL Server (for database logging)
- Webcam or video files

### Quick Setup
```bash
# Clone the repository
git clone <repository-url>
cd pose_detection_system

# Install dependencies
pip install -r requirements.txt

# Auto-download models (optional - they download automatically)
python setup.py

# Configure MySQL (edit the generated template)
# config/mysql_config.json will be created automatically
```

### MySQL Setup
1. Create database:
   ```sql
   CREATE DATABASE occupancy_tracking;
   ```

2. Update `config/mysql_config.json`:
   ```json
   {
       "host": "localhost",
       "user": "your_username",
       "password": "your_password", 
       "database": "occupancy_tracking",
       "port": 3306
   }
   ```

## 🎮 Usage

### Basic Usage
```bash
python main.py
```

### Configuration Options

#### 1. **Functionality Modes**
Edit `functionality` in `main.py`:
```python
# Detection only (faster, basic occupancy tracking)
functionality = FUNCTIONALITY_DETECTION_ONLY  # 0

# Full pose analysis (slower, detailed pose detection)  
functionality = FUNCTIONALITY_FULL_POSE       # 1
```

#### 2. **ROI Configuration**
Customize workstations in `config/settings.py`:
```python
DEFAULT_ROIS = [
    {"name": "Workstation_1", "rect": (110, 70, 200, 300), "color": (0, 255, 0)},
    {"name": "Workstation_2", "rect": (620, 110, 175, 200), "color": (255, 0, 0)},
    {"name": "Workstation_3", "rect": (440, 80, 175, 220), "color": (0, 0, 255)},
]
```

#### 3. **Video Input/Output**
Update paths in `main.py`:
```python
input_video = "data/input/your_video.mp4"
output_video = "data/output/processed_video.mp4"
```

## 📊 Functionality Modes Comparison

| Feature | Detection Only (0) | Full Pose (1) |
|---------|-------------------|---------------|
| **Speed** | ⚡ Fast | 🐌 Slower |
| **Person Detection** | ✅ YOLO | ✅ YOLO |
| **Pose Analysis** | ❌ None | ✅ MediaPipe |
| **Working Pose Detection** | ❌ None | ✅ Elbow angle analysis |
| **Time Tracking** | ✅ Presence-based | ✅ Pose-based |
| **Pose Visualization** | ❌ None | ✅ Skeleton overlay |
| **Logging** | 📝 Occupancy logs | 📝 Detailed pose data |
| **Use Case** | Basic monitoring | Ergonomic analysis |

## 📈 Output & Logging

### Console Output
```
=== Final Workstation Occupation Times ===
Workstation_1: 2m 15.3s
Workstation_2: 0.0s  
Workstation_3: 1m 42.1s

=== Logging Final Occupancy Times to MySQL ===
✓ Workstation_1: 2m 15.3s -> MySQL
✓ Workstation_2: 0.0s -> MySQL
✓ Workstation_3: 1m 42.1s -> MySQL
✓ All occupancy timings saved to MySQL successfully!
```

### File Logging
- **Pose Mode**: `logs/pose_data_YYYYMMDD_HHMMSS.log`
- **Detection Mode**: `logs/occupancy_data_YYYYMMDD_HHMMSS.log`

### MySQL Database
Two main tables:
- `processing_sessions`: Video processing metadata
- `occupancy_records`: Final ROI occupancy timings

## 🔧 Advanced Configuration

### Pose Detection Parameters
```python
# Elbow angle range for "working" pose detection
LAPTOP_POSE_ANGLE_RANGE = (70, 160)

# Pose confidence buffer
POSE_BUFFER_SIZE = 10
POSE_CONFIDENCE_THRESHOLD = 6
```

### Detection Thresholds
```python
# YOLO confidence threshold
confidence_threshold = 0.35

# Person class ID (COCO dataset)
PERSON_CLASS_ID = 0
```

## 📊 Database Schema

### `processing_sessions`
| Field | Type | Description |
|-------|------|-------------|
| session_id | INT | Unique session identifier |
| video_file | VARCHAR(500) | Input video path |
| processing_mode | ENUM | 'detection_only' or 'full_pose' |
| start_time | DATETIME | Processing start time |
| end_time | DATETIME | Processing end time |
| total_frames | INT | Video frame count |
| video_fps | FLOAT | Video frame rate |
| video_duration | FLOAT | Video duration in seconds |

### `occupancy_records`
| Field | Type | Description |
|-------|------|-------------|
| record_id | INT | Unique record identifier |
| session_id | INT | Links to processing session |
| roi_name | VARCHAR(100) | ROI name (e.g., "Workstation_1") |
| total_occupation_time | FLOAT | Total time in seconds |
| occupation_time_formatted | VARCHAR(50) | Human-readable format |
| roi_coordinates | JSON | ROI position and dimensions |
| roi_color | JSON | ROI color values |

## 🔍 Sample Database Queries

```sql
-- Recent processing sessions
SELECT * FROM processing_sessions ORDER BY start_time DESC LIMIT 10;

-- Occupancy data for specific session
SELECT roi_name, occupation_time_formatted 
FROM occupancy_records 
WHERE session_id = 1 
ORDER BY total_occupation_time DESC;

-- Average occupancy by workstation
SELECT roi_name, AVG(total_occupation_time) as avg_time
FROM occupancy_records 
GROUP BY roi_name 
ORDER BY avg_time DESC;

-- Daily occupancy statistics
SELECT DATE(start_time) as date, 
       SUM(total_occupation_time) as total_time,
       COUNT(*) as sessions
FROM processing_sessions ps
JOIN occupancy_records or ON ps.session_id = or.session_id
GROUP BY DATE(start_time);
```

## ⚡ Performance Tips

1. **Use Detection-Only Mode** for basic occupancy tracking (much faster)
2. **Optimize ROI Sizes** - smaller ROIs = better performance
3. **Adjust Confidence Thresholds** based on your environment
4. **Use GPU** if available for YOLO processing
5. **Process Lower Resolution Videos** for faster results

## 🛠️ Troubleshooting

### Common Issues

**Models not downloading:**
```bash
python setup.py
```

**MySQL connection errors:**
- Check `config/mysql_config.json`
- Ensure MySQL server is running
- Verify database exists

**Video processing errors:**
- Check video file path
- Ensure output directory exists
- Verify video codec compatibility

**Performance issues:**
- Use `functionality=0` for faster processing
- Reduce video resolution
- Optimize ROI placement

## 📝 Dependencies

- `opencv-python>=4.8.0` - Computer vision
- `ultralytics>=8.0.0` - YOLOv11 object detection  
- `torch>=2.0.0` - PyTorch for neural networks
- `mediapipe>=0.10.0` - Pose detection
- `numpy>=1.24.0` - Numerical computations
- `mysql-connector-python>=8.0.0` - MySQL database

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🎯 Use Cases

- **Workplace Analytics**: Monitor desk occupancy and work patterns
- **Ergonomic Studies**: Analyze working postures and body positioning  
- **Productivity Tracking**: Measure active work time vs. idle time
- **Space Utilization**: Optimize office layout and resource allocation
- **Safety Monitoring**: Ensure proper ergonomic practices
- **Research**: Behavioral analysis in controlled environments

## 📞 Support

For support, issues, or feature requests, please open an issue in the repository.

---

**Built with ❤️ using OpenCV, YOLO, and MediaPipe**