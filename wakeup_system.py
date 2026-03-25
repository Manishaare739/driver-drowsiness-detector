"""
wakeup_system.py - Multi-sensory driver wake-up system
"""

import cv2
import numpy as np
import pygame
import threading
import time
import random
import os

class DriverWakeUpSystem:
    def __init__(self):
        pygame.mixer.init()
        
        # Wake-up methods
        self.wakeup_methods = {
            'audio': self.audio_alert,
            'visual': self.visual_stimuli,
            'vibration': self.vibration_alert,
            'aromatic': self.aromatic_alert,
            'temperature': self.temperature_alert,
            'physical': self.physical_stimuli
        }
        
        # Current wake-up intensity (0-100)
        self.intensity = 0
        self.wakeup_active = False
        
    def audio_alert(self, intensity):
        """Progressive audio alerts"""
        print(f"🔊 Audio Alert at {intensity}%")
        
        # Different sounds based on intensity
        if intensity < 30:
            # Gentle beep
            frequency = 440  # A4 note
            duration = 0.5
        elif intensity < 60:
            # Loud alarm
            frequency = 880  # A5 note
            duration = 1.0
        else:
            # Urgent siren
            frequency = 1760  # A6 note
            duration = 2.0
            
        # Play sound in thread
        threading.Thread(target=self._play_tone, 
                        args=(frequency, duration)).start()
    
    def _play_tone(self, frequency, duration):
        """Generate and play a tone"""
        import wave
        import struct
        import math
        
        # Create temp wave file
        filename = f"temp_alert_{random.randint(1000,9999)}.wav"
        
        with wave.open(filename, 'w') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(44100)
            
            for i in range(int(44100 * duration)):
                value = int(32767.0 * math.sin(2.0 * math.pi * frequency * i / 44100))
                data = struct.pack('<h', value)
                wav_file.writeframesraw(data)
        
        # Play and cleanup
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        time.sleep(duration + 0.5)
        os.remove(filename)
    
    def visual_stimuli(self, intensity):
        """Visual wake-up stimuli"""
        print(f"💡 Visual Stimuli at {intensity}%")
        
        if intensity > 50:
            # Create bright flashing window
            import tkinter as tk
            
            def flash_window():
                root = tk.Tk()
                root.title("⚠ WAKE UP! ⚠")
                root.configure(bg='red')
                root.attributes('-fullscreen', True)
                root.attributes('-topmost', True)
                
                label = tk.Label(root, text="🚨 WAKE UP! 🚨", 
                               font=("Arial", 72, "bold"),
                               fg="white", bg="red")
                label.pack(expand=True)
                
                # Flash effect
                for _ in range(10):
                    root.configure(bg='red' if _ % 2 == 0 else 'white')
                    label.configure(bg='red' if _ % 2 == 0 else 'white',
                                  fg='white' if _ % 2 == 0 else 'red')
                    root.update()
                    time.sleep(0.3)
                
                root.destroy()
            
            threading.Thread(target=flash_window).start()
    
    def vibration_alert(self, intensity):
        """Simulate vibration (would connect to hardware)"""
        print(f"📳 Vibration Alert at {intensity}%")
        
        # Simulate vibration pattern
        patterns = {
            'low': [0.1, 0.1, 0.1],
            'medium': [0.2, 0.1, 0.2, 0.1, 0.2],
            'high': [0.3, 0.1, 0.3, 0.1, 0.3, 0.1, 0.3]
        }
        
        pattern = patterns['high' if intensity > 70 else 'medium' if intensity > 40 else 'low']
        
        for duration in pattern:
            print(f"📳 VIBRATE for {duration}s")
            time.sleep(duration)
            print("📳 STOP")
            time.sleep(0.1)
    
    def aromatic_alert(self, intensity):
        """Alert using scent (conceptual)"""
        print(f"👃 Aromatic Alert at {intensity}%")
        scents = ["Peppermint", "Coffee", "Citrus", "Eucalyptus"]
        selected = random.choice(scents)
        print(f"🌿 Releasing {selected} scent to wake you up!")
        
    def temperature_alert(self, intensity):
        """Temperature change alert (conceptual)"""
        print(f"🌡 Temperature Alert at {intensity}%")
        if intensity > 70:
            print("❄️ Activating cool air to increase alertness")
        else:
            print("💨 Gentle airflow to keep you awake")
    
    def physical_stimuli(self, intensity):
        """Physical stimuli (seat vibration, etc.)"""
        print(f"🪑 Physical Stimuli at {intensity}%")
        
        if intensity > 80:
            print("⚡ Seat vibration and gentle air puff")
        elif intensity > 50:
            print("💺 Seat vibration")
    
    def activate_wakeup(self, drowsiness_score, duration=10):
        """Activate wake-up sequence based on drowsiness"""
        self.wakeup_active = True
        self.intensity = min(100, drowsiness_score)
        
        print("\n" + "="*60)
        print(f"🚨 WAKE-UP SEQUENCE ACTIVATED (Intensity: {self.intensity}%)")
        print("="*60)
        
        # Select methods based on intensity
        methods_to_use = []
        
        if self.intensity >= 80:
            methods_to_use = ['audio', 'visual', 'vibration', 'physical']
        elif self.intensity >= 50:
            methods_to_use = ['audio', 'visual', 'vibration']
        else:
            methods_to_use = ['audio', 'visual']
        
        # Add variety
        if self.intensity > 30 and random.random() > 0.5:
            methods_to_use.append('aromatic')
        
        # Execute wake-up methods
        threads = []
        for method in methods_to_use:
            if method in self.wakeup_methods:
                t = threading.Thread(target=self.wakeup_methods[method], 
                                    args=(self.intensity,))
                t.start()
                threads.append(t)
                time.sleep(0.5)  # Stagger the alerts
        
        # Wait for completion
        for t in threads:
            t.join(timeout=duration)
        
        self.wakeup_active = False
        print("\n✅ Wake-up sequence completed")
    
    def get_wakeup_recommendation(self, score):
        """Get recommended wake-up action"""
        if score < 30:
            return "You're alert! No action needed."
        elif score < 50:
            return "💡 Mild drowsiness: Take deep breaths and stretch"
        elif score < 70:
            return "⚠ Moderate drowsiness: Play energetic music and open window"
        elif score < 85:
            return "🚨 High drowsiness: Pull over safely for 15-minute nap"
        else:
            return "🆘 CRITICAL: Stop driving immediately! Emergency rest required."

# Test the system
if __name__ == "__main__":
    wakeup = DriverWakeUpSystem()
    
    # Test different intensities
    for score in [30, 60, 90]:
        print(f"\n🎯 Testing with drowsiness score: {score}%")
        print(f"Recommendation: {wakeup.get_wakeup_recommendation(score)}")
        wakeup.activate_wakeup(score, duration=3)  # Short duration for testing