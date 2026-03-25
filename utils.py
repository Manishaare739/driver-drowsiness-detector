# utils.py
import cv2
import numpy as np
import json
import os
from datetime import datetime

def calculate_ear(eye_points):
    """Calculate Eye Aspect Ratio"""
    A = np.linalg.norm(eye_points[1] - eye_points[5])
    B = np.linalg.norm(eye_points[2] - eye_points[4])
    C = np.linalg.norm(eye_points[0] - eye_points[3])
    ear = (A + B) / (2.0 * C)
    return ear

def calculate_mar(mouth_points):
    """Calculate Mouth Aspect Ratio"""
    A = np.linalg.norm(mouth_points[2] - mouth_points[10])
    B = np.linalg.norm(mouth_points[4] - mouth_points[8])
    C = np.linalg.norm(mouth_points[0] - mouth_points[6])
    mar = (A + B) / (2.0 * C)
    return mar

def draw_text_with_background(img, text, position, font_scale=0.7, 
                             text_color=(255, 255, 255), bg_color=(0, 0, 0), 
                             thickness=2, padding=5):
    """Draw text with background rectangle"""
    font = cv2.FONT_HERSHEY_SIMPLEX
    (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    
    x, y = position
    # Draw background rectangle
    cv2.rectangle(img, 
                 (x - padding, y - text_height - padding),
                 (x + text_width + padding, y + padding),
                 bg_color, -1)
    
    # Draw text
    cv2.putText(img, text, (x, y), font, font_scale, text_color, thickness)
    
    return img

def create_alarm_file():
    """Create a simple beep sound file if not exists"""
    import wave
    import struct
    import math
    
    if not os.path.exists("alarm.wav"):
        print("Creating alarm.wav...")
        
        frame_rate = 44100
        duration = 1.0
        frequency = 880  # A5 note
        
        frames = int(frame_rate * duration)
        
        with wave.open("alarm.wav", 'w') as wav_file:
            # Set parameters
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 2 bytes per sample
            wav_file.setframerate(frame_rate)
            
            # Generate sine wave
            for i in range(frames):
                t = float(i) / frame_rate
                # Create a beeping sound (on/off)
                if int(t * 4) % 2 == 0:  # Alternate every 0.25 seconds
                    value = int(32767.0 * math.sin(2.0 * math.pi * frequency * t))
                else:
                    value = 0
                
                data = struct.pack('<h', value)
                wav_file.writeframesraw(data)
        
        print("alarm.wav created successfully!")

class PerformanceMonitor:
    """Monitor system performance"""
    def __init__(self):
        self.fps_history = []
        self.frame_times = []
        self.last_time = datetime.now()
        
    def update(self):
        """Update FPS calculation"""
        current_time = datetime.now()
        delta = (current_time - self.last_time).total_seconds()
        self.last_time = current_time
        
        if delta > 0:
            fps = 1.0 / delta
            self.fps_history.append(fps)
            
            # Keep only last 30 values
            if len(self.fps_history) > 30:
                self.fps_history.pop(0)
            
            return fps
        return 0
    
    def get_avg_fps(self):
        """Get average FPS"""
        if self.fps_history:
            return sum(self.fps_history) / len(self.fps_history)
        return 0

def save_driver_profile(profile_data, filename="driver_profile.json"):
    """Save driver profile data"""
    with open(filename, 'w') as f:
        json.dump(profile_data, f, indent=4)

def load_driver_profile(filename="driver_profile.json"):
    """Load driver profile data"""
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            return json.load(f)
    return {}