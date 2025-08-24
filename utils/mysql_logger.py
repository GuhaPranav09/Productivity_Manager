import pymysql
from datetime import datetime
import os
import json


class MySQLLogger:
    """MySQL database logger for occupancy timings"""
    
    def __init__(self, config_file='config/mysql_config.json'):
        """
        Initialize MySQL logger
        
        Args:
            config_file (str): Path to MySQL configuration file
        """
        self.connection = None
        self.cursor = None
        self.config_file = config_file
        self.connect()
    
    def connect(self):
        """Connect to MySQL database, create database if not exists"""
        try:
            config = self.load_config()
            db_name = config['database']

            # First connect without DB
            temp_conn = pymysql.connect(
                host=config['host'],
                user=config['user'],
                password=config['password'],
                port=config.get('port', 3306),
                cursorclass=pymysql.cursors.DictCursor
            )
            temp_cursor = temp_conn.cursor()

            temp_cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
            temp_conn.commit()
            temp_cursor.close()
            temp_conn.close()

            # Now connect to actual DB
            self.connection = pymysql.connect(
                host=config['host'],
                user=config['user'],
                password=config['password'],
                database=db_name,
                port=config.get('port', 3306),
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=False  # mimic mysql.connector behavior
            )

            self.cursor = self.connection.cursor()
            print(f"MySQL connection established successfully! Using database: {db_name}")

            self.create_tables()

        except FileNotFoundError:
            print(f"MySQL config file not found: {self.config_file}")
            print("Creating template config file...")
            self.create_template_config()
            print("Please update the config file with your MySQL credentials.")

        except pymysql.MySQLError as e:
            print(f"MySQL connection error: {e}")
            self.connection = None
            self.cursor = None
        except Exception as e:
            print(f"Unexpected error connecting to MySQL: {e}")
            self.connection = None
            self.cursor = None


    
    def load_config(self):
        """Load MySQL configuration from JSON file"""
        with open(self.config_file, 'r') as f:
            return json.load(f)
    
    def create_template_config(self):
        """Create a template MySQL configuration file"""
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        
        template_config = {
            "host": "localhost",
            "user": "your_username",
            "password": "your_password",
            "database": "occupancy_tracking",
            "port": 3306
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(template_config, f, indent=4)
        
        print(f"Template config created at: {self.config_file}")
        print("Please update it with your MySQL credentials and run again.")
    
    def create_tables(self):
        """Create necessary tables if they don't exist"""
        
        # Sessions table - stores each processing session
        sessions_table = """
        CREATE TABLE IF NOT EXISTS processing_sessions (
            session_id INT AUTO_INCREMENT PRIMARY KEY,
            video_file VARCHAR(500),
            processing_mode ENUM('detection_only', 'full_pose') NOT NULL,
            start_time DATETIME NOT NULL,
            end_time DATETIME,
            total_frames INT,
            video_fps FLOAT,
            video_duration FLOAT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        # Occupancy records table - stores final timings for each ROI per session
        occupancy_table = """
        CREATE TABLE IF NOT EXISTS occupancy_records (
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
        )
        """
        
        self.cursor.execute(sessions_table)
        self.cursor.execute(occupancy_table)
        self.connection.commit()
        print("MySQL tables created/verified successfully!")
    
    def start_session(self, video_file, processing_mode, total_frames=None, video_fps=None):
        """
        Start a new processing session
        
        Args:
            video_file (str): Path to the video file being processed
            processing_mode (str): 'detection_only' or 'full_pose'
            total_frames (int): Total number of frames in video
            video_fps (float): Video FPS
            
        Returns:
            int: Session ID
        """
        if not self.connection:
            print("No MySQL connection available")
            return None
        
        try:
            # Calculate video duration if fps and frames are provided
            video_duration = None
            if total_frames and video_fps:
                video_duration = total_frames / video_fps
            
            query = """
            INSERT INTO processing_sessions 
            (video_file, processing_mode, start_time, total_frames, video_fps, video_duration)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            values = (
                video_file,
                processing_mode,
                datetime.now(),
                total_frames,
                video_fps,
                video_duration
            )
            
            self.cursor.execute(query, values)
            self.connection.commit()
            
            session_id = self.cursor.lastrowid
            print(f"Started MySQL session {session_id} for {processing_mode} mode")
            return session_id
            
        except pymysql.MySQLError as e:
            print(f"Error starting MySQL session: {e}")
            return None
       

    
    def end_session(self, session_id):
        """
        End a processing session
        
        Args:
            session_id (int): Session ID to end
        """
        if not self.connection or not session_id:
            return
        
        try:
            query = "UPDATE processing_sessions SET end_time = %s WHERE session_id = %s"
            self.cursor.execute(query, (datetime.now(), session_id))
            self.connection.commit()
            print(f"Ended MySQL session {session_id}")
            
        except pymysql.MySQLError as e:
            print(f"Error ending MySQL session: {e}")
    
    def log_occupancy_timings(self, session_id, rois, time_tracker):
        """
        Log final occupancy timings to MySQL database
        
        Args:
            session_id (int): Session ID
            rois (list): List of ROI dictionaries
            time_tracker (TimeTracker): Time tracker instance
        """
        if not self.connection or not session_id:
            print("No MySQL connection or session available")
            return
        
        try:
            print("\n" + "=" * 60)
            print("=== Logging Final Occupancy Times to MySQL ===")
            
            for roi in rois:
                roi_name = roi["name"]
                total_time = time_tracker.roi_total_time[roi_name]
                time_str = time_tracker.format_time_duration(total_time)
                
                # Prepare ROI coordinates and color as JSON
                roi_coordinates = {
                    "x": roi["rect"][0],
                    "y": roi["rect"][1], 
                    "width": roi["rect"][2],
                    "height": roi["rect"][3]
                }
                
                roi_color = {
                    "b": roi["color"][0],
                    "g": roi["color"][1],
                    "r": roi["color"][2]
                }
                
                query = """
                INSERT INTO occupancy_records 
                (session_id, roi_name, total_occupation_time, occupation_time_formatted, 
                 roi_coordinates, roi_color)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                
                values = (
                    session_id,
                    roi_name,
                    total_time,
                    time_str,
                    json.dumps(roi_coordinates),
                    json.dumps(roi_color)
                )
                
                self.cursor.execute(query, values)
                print(f"✓ {roi_name}: {time_str} -> MySQL")
            
            self.connection.commit()
            print("✓ All occupancy timings saved to MySQL successfully!")
            print("=" * 60)
            
        except pymysql.MySQLError as e:
            print(f"Error logging to MySQL: {e}")
        except Exception as e:
            print(f"Unexpected error logging to MySQL: {e}")
    
    def get_recent_sessions(self, limit=10):
        """
        Get recent processing sessions
        
        Args:
            limit (int): Number of recent sessions to retrieve
            
        Returns:
            list: List of session records
        """
        if not self.connection:
            return []
        
        try:
            query = """
            SELECT session_id, video_file, processing_mode, start_time, end_time, 
                   total_frames, video_fps, video_duration
            FROM processing_sessions 
            ORDER BY start_time DESC 
            LIMIT %s
            """
            
            self.cursor.execute(query, (limit,))
            return self.cursor.fetchall()
            
        except pymysql.MySQLError as e:
            print(f"Error retrieving sessions: {e}")
            return []
    
    def get_occupancy_records(self, session_id):
        """
        Get occupancy records for a specific session
        
        Args:
            session_id (int): Session ID
            
        Returns:
            list: List of occupancy records
        """
        if not self.connection:
            return []
        
        try:
            query = """
            SELECT record_id, roi_name, total_occupation_time, 
                   occupation_time_formatted, roi_coordinates, roi_color
            FROM occupancy_records 
            WHERE session_id = %s
            ORDER BY roi_name
            """
            
            self.cursor.execute(query, (session_id,))
            return self.cursor.fetchall()
            
        except pymysql.MySQLError as e:
            print(f"Error retrieving occupancy records: {e}")
            return []
    
    def close(self):
        """Close MySQL connection"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
            print("MySQL connection closed")
        except pymysql.MySQLError as e:
            print(f"Error closing MySQL connection: {e}")
    
    def __del__(self):
        """Cleanup: Close connection when logger is destroyed"""
        self.close()