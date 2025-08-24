# MySQL Database Schema for Occupancy Tracking

## Overview
The system uses two main tables to store occupancy tracking data with proper relationships and indexing.

## Tables

### 1. `processing_sessions`
Stores information about each video processing session.

```sql
CREATE TABLE processing_sessions (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    video_file VARCHAR(500),
    processing_mode ENUM('detection_only', 'full_pose') NOT NULL,
    start_time DATETIME NOT NULL,
    end_time DATETIME,
    total_frames INT,
    video_fps FLOAT,
    video_duration FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Fields:**
- `session_id`: Unique identifier for each processing session
- `video_file`: Path to the processed video file
- `processing_mode`: Either 'detection_only' (functionality=0) or 'full_pose' (functionality=1)
- `start_time`: When processing started
- `end_time`: When processing completed
- `total_frames`: Number of frames in the video
- `video_fps`: Video frame rate
- `video_duration`: Duration of video in seconds
- `created_at`: Record creation timestamp

### 2. `occupancy_records`
Stores final occupancy timings for each ROI in each session.

```sql
CREATE TABLE occupancy_records (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    roi_name VARCHAR(100) NOT NULL,
    total_occupation_time FLOAT NOT NULL,
    occupation_time_formatted VARCHAR(50),
    roi_coordinates JSON,
    roi_color JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES processing_sessions(session_id) ON DELETE CASCADE,
    INDEX idx_session_roi (session_id, roi_name)
);
```

**Fields:**
- `record_id`: Unique identifier for each occupancy record
- `session_id`: Links to the processing session (foreign key)
- `roi_name`: Name of the ROI (e.g., "Workstation_1")
- `total_occupation_time`: Total time in seconds
- `occupation_time_formatted`: Human-readable time format (e.g., "2m 15.3s")
- `roi_coordinates`: JSON object with x, y, width, height
- `roi_color`: JSON object with BGR color values
- `created_at`: Record creation timestamp

## Sample Data

### processing_sessions table:
| session_id | video_file | processing_mode | start_time | end_time | total_frames | video_fps | video_duration |
|------------|------------|-----------------|------------|----------|--------------|-----------|----------------|
| 1 | data/input/video.mp4 | full_pose | 2024-12-25 14:30:15 | 2024-12-25 14:32:45 | 3600 | 30.0 | 120.0 |
| 2 | data/input/test.mp4 | detection_only | 2024-12-25 15:15:30 | 2024-12-25 15:16:10 | 1200 | 25.0 | 48.0 |

### occupancy_records table:
| record_id | session_id | roi_name | total_occupation_time | occupation_time_formatted | roi_coordinates | roi_color |
|-----------|------------|----------|----------------------|---------------------------|-----------------|-----------|
| 1 | 1 | Workstation_1 | 135.5 | 2m 15.5s | {"x":110,"y":70,"width":200,"height":300} | {"b":0,"g":255,"r":0} |
| 2 | 1 | Workstation_2 | 0.0 | 0.0s | {"x":620,"y":110,"width":175,"height":200} | {"b":255,"g":0,"r":0} |
| 3 | 1 | Workstation_3 | 67.2 | 1m 7.2s | {"x":440,"y":80,"width":175,"height":220} | {"b":0,"g":0,"r":255} |

## Configuration

Create `config/mysql_config.json`:
```json
{
    "host": "localhost",
    "user": "your_username", 
    "password": "your_password",
    "database": "occupancy_tracking",
    "port": 3306
}
```

## Features

1. **Automatic Table Creation**: Tables are created automatically if they don't exist
2. **Session Tracking**: Each video processing run gets a unique session ID
3. **Referential Integrity**: Foreign key relationships maintain data consistency
4. **JSON Storage**: ROI coordinates and colors stored as JSON for flexibility
5. **Indexing**: Optimized queries with proper indexing
6. **Data Types**: Appropriate data types for performance and storage efficiency

## Usage Examples

### Query recent sessions:
```sql
SELECT * FROM processing_sessions ORDER BY start_time DESC LIMIT 10;
```

### Query occupancy for a specific session:
```sql
SELECT roi_name, occupation_time_formatted, total_occupation_time 
FROM occupancy_records 
WHERE session_id = 1 
ORDER BY total_occupation_time DESC;
```

### Query average occupancy by ROI:
```sql
SELECT roi_name, AVG(total_occupation_time) as avg_time
FROM occupancy_records 
GROUP BY roi_name 
ORDER BY avg_time DESC;
```