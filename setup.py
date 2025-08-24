#!/usr/bin/env python3
"""
Setup script for the pose detection system.
This script will download the required models if they don't exist.
"""

import os
import sys
import urllib.request
import json
from ultralytics import YOLO

def download_models():
    """Download required model files if they don't exist"""
    
    # Create models_data directory
    models_dir = "models_data"
    os.makedirs(models_dir, exist_ok=True)
    
    # YOLO model
    yolo_path = os.path.join(models_dir, "yolo11n.pt")
    if not os.path.exists(yolo_path):
        print("Downloading YOLO11n model...")
        try:
            model = YOLO('yolo11n.pt')
            # Move to models_data directory
            if hasattr(model, 'ckpt_path') and os.path.exists(model.ckpt_path):
                import shutil
                shutil.move(model.ckpt_path, yolo_path)
                print(f"YOLO model saved to: {yolo_path}")
            else:
                print("YOLO model downloaded successfully")
        except Exception as e:
            print(f"Error downloading YOLO model: {e}")
    else:
        print(f"YOLO model already exists: {yolo_path}")
    
    # MediaPipe model
    mediapipe_path = os.path.join(models_dir, "pose_landmarker_full.task")
    if not os.path.exists(mediapipe_path):
        print("Downloading MediaPipe pose model...")
        try:
            url = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task"
            urllib.request.urlretrieve(url, mediapipe_path)
            print(f"MediaPipe model saved to: {mediapipe_path}")
        except Exception as e:
            print(f"Error downloading MediaPipe model: {e}")
    else:
        print(f"MediaPipe model already exists: {mediapipe_path}")
    
    print("\nModel setup complete!")
    print(f"Models stored in: {os.path.abspath(models_dir)}")

def install_requirements():
    """Install required packages"""
    import subprocess
    
    requirements = [
        "opencv-python>=4.8.0",
        "ultralytics>=8.0.0", 
        "torch>=2.0.0",
        "mediapipe>=0.10.0",
        "numpy>=1.24.0",
        "pymysql>=1.1.0"
    ]
    
    print("Installing required packages...")
    for req in requirements:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", req])
        except subprocess.CalledProcessError as e:
            print(f"Error installing {req}: {e}")

def create_config_templates():
    """Create config template files if missing"""
    config_dir = "config"
    os.makedirs(config_dir, exist_ok=True)

    mysql_config_path = os.path.join(config_dir, "mysql_config.json")
    if not os.path.exists(mysql_config_path):
        template = {
            "host": "localhost",
            "user": "your_username",
            "password": "your_password",
            "database": "occupancy_tracking",
            "port": 3306
        }
        with open(mysql_config_path, "w") as f:
            json.dump(template, f, indent=4)
        print(f"MySQL config template created at: {mysql_config_path}")
        print("⚠️ Please update it with your MySQL credentials before running main.py.")
    else:
        print(f"MySQL config already exists: {mysql_config_path}")

def main():
    """Main setup function"""
    print("=" * 60)
    print("Pose Detection System Setup")
    print("=" * 60)
    
    # Install requirements
    install_requirements()
    print("\n" + "=" * 60)
    
    # Download models
    download_models()
    print("\n" + "=" * 60)

    create_config_templates()
    print("\n" + "=" * 60)

    print("Setup complete! You can now run: python main.py")
    print("=" * 60)

if __name__ == "__main__":
    main()