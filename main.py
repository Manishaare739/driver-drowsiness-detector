"""
main_final_working.py - CLEAN DRIVER DROWSINESS DETECTION SYSTEM
- No eye/mouth symbols on camera
- Clear voice alerts
- Loud alarm sound
- Email notifications
- Professional reports
"""

import cv2
import mediapipe as mp
import numpy as np
import pyttsx3
import time
import threading
import smtplib
import os
import csv
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from collections import deque
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import pygame
import wave
import struct
import math
import warnings
warnings.filterwarnings('ignore')

# ==================== EMAIL CONFIGURATION ====================
SENDER_EMAIL = "Harshith1276@gmail.com"
APP_PASSWORD = "nsjw okxb hvbe xnse"
RECEIVER_EMAIL = "23r21a0537@mlrit.ac.in"

# ==================== DETECTION PARAMETERS ====================
EAR_THRESHOLD = 0.23          # Eye closure threshold
CONSECUTIVE_FRAMES = 8        # Frames needed before alert
ALERT_COOLDOWN = 5            # Seconds between alerts
EMAIL_COOLDOWN = 30           # Seconds between emails

# ==================== CREATE LOUD ALARM SOUND ====================
def create_alarm_sound():
    """Create a loud, attention-grabbing alarm sound"""
    if not os.path.exists("alarm.wav"):
        print("🔊 Creating alarm sound...")
        with wave.open("alarm.wav", 'w') as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(44100)
            # Create a pulsating alarm sound
            for i in range(44100 * 3):  # 3 seconds
                # Alternating frequencies for attention
                if i < 44100:
                    freq = 880  # High pitch
                elif i < 88200:
                    freq = 440  # Low pitch
                else:
                    freq = 880
                value = int(32767.0 * math.sin(2.0 * math.pi * freq * i / 44100))
                data = struct.pack('<h', value)
                wav.writeframesraw(data)
        print("✅ Alarm sound created!")

create_alarm_sound()
pygame.mixer.init()

# ==================== INITIALIZE MEDIAPIPE ====================
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Eye landmarks
LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

# ==================== VOICE ALERT ====================
voice_engine = pyttsx3.init()
voice_engine.setProperty('rate', 150)
voice_engine.setProperty('volume', 1.0)

def speak_alert(message):
    """Speak voice alert"""
    def _speak():
        try:
            voice_engine.say(message)
            voice_engine.runAndWait()
        except:
            print(f"🔊 {message}")
    threading.Thread(target=_speak, daemon=True).start()

def play_alarm():
    """Play loud alarm sound"""
    try:
        pygame.mixer.music.load("alarm.wav")
        pygame.mixer.music.play(-1)  # -1 means loop indefinitely
    except:
        print("\a" * 5)  # System beep

def stop_alarm():
    """Stop alarm sound"""
    try:
        pygame.mixer.music.stop()
    except:
        pass

# ==================== HELPER FUNCTIONS ====================
def euclidean_distance(p1, p2):
    """Calculate Euclidean distance"""
    return np.linalg.norm(np.array(p1) - np.array(p2))

def eye_aspect_ratio(landmarks, eye_indices, width, height):
    """Calculate Eye Aspect Ratio"""
    points = []
    for idx in eye_indices:
        x = int(landmarks[idx].x * width)
        y = int(landmarks[idx].y * height)
        points.append((x, y))
    
    A = euclidean_distance(points[1], points[5])
    B = euclidean_distance(points[2], points[4])
    C = euclidean_distance(points[0], points[3])
    
    if C == 0:
        return 0.35
    return (A + B) / (2.0 * C)

def send_email_alert(score, screenshot_path):
    """Send email alert with screenshot"""
    subject = f"🚨 DRIVER DROWSINESS ALERT - Score: {score}%"
    
    body = f"""
    🚗 DRIVER DROWSINESS DETECTION SYSTEM
    ======================================
    
    ⚠ URGENT: High Drowsiness Detected!
    
    Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    Drowsiness Score: {score}%
    
    Action Required: Driver needs immediate attention!
    
    Please check on the driver immediately.
    ======================================
    """
    
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL
    
    if screenshot_path and os.path.exists(screenshot_path):
        try:
            with open(screenshot_path, 'rb') as f:
                img = MIMEImage(f.read())
                img.add_header('Content-Disposition', 'attachment', 
                              filename=os.path.basename(screenshot_path))
                msg.attach(img)
        except:
            pass
    
    try:
        password_clean = APP_PASSWORD.replace(" ", "")
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(SENDER_EMAIL, password_clean)
        server.send_message(msg)
        server.quit()
        print(f"✅ Email alert sent to {RECEIVER_EMAIL}")
        return True
    except Exception as e:
        print(f"❌ Email failed: {e}")
        return False

def log_event(event_type, details):
    """Log event to CSV"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open('drowsiness_log.csv', 'a', newline='', encoding='utf-8') as f:
        f.write(f"{timestamp},{event_type},{details}\n")

def generate_report(scores, ears, alerts, duration):
    """Generate professional report with graphs"""
    if not scores:
        return
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('🚗 Driver Drowsiness Detection System - Session Report', 
                fontsize=16, fontweight='bold')
    
    # 1. Drowsiness Score Timeline
    ax1 = axes[0, 0]
    ax1.plot(scores, 'b-', linewidth=2, alpha=0.8)
    ax1.axhline(y=30, color='g', linestyle='--', linewidth=1.5, label='Safe Threshold')
    ax1.axhline(y=60, color='r', linestyle='--', linewidth=1.5, label='Risk Threshold')
    ax1.set_title('Drowsiness Score Timeline', fontsize=12, fontweight='bold')
    ax1.set_xlabel('Frame Number')
    ax1.set_ylabel('Score (%)')
    ax1.set_ylim(0, 100)
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Score Distribution
    ax2 = axes[0, 1]
    ax2.hist(scores, bins=20, color='skyblue', edgecolor='black', alpha=0.7)
    ax2.axvline(x=30, color='g', linestyle='--', label='Safe')
    ax2.axvline(x=60, color='r', linestyle='--', label='Risk')
    ax2.set_title('Drowsiness Score Distribution', fontsize=12, fontweight='bold')
    ax2.set_xlabel('Score (%)')
    ax2.set_ylabel('Frequency')
    ax2.legend()
    
    # 3. EAR Timeline
    ax3 = axes[1, 0]
    ax3.plot(ears, 'g-', linewidth=2, alpha=0.8)
    ax3.axhline(y=EAR_THRESHOLD, color='r', linestyle='--', linewidth=1.5, 
                label='Drowsy Threshold')
    ax3.set_title('Eye Aspect Ratio (EAR) Timeline', fontsize=12, fontweight='bold')
    ax3.set_xlabel('Frame Number')
    ax3.set_ylabel('EAR Value')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # 4. Statistics
    ax4 = axes[1, 1]
    ax4.axis('off')
    
    safe = sum(1 for s in scores if s < 30)
    warning = sum(1 for s in scores if 30 <= s < 60)
    risk = sum(1 for s in scores if s >= 60)
    
    stats = f"""
    ════════════════════════════════════════════════════
                    SESSION STATISTICS
    ════════════════════════════════════════════════════
    
    📊 BASIC INFORMATION
    ────────────────────────────────────────────────────
    Session Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)
    Total Frames Analyzed: {len(scores)}
    Drowsy Alerts Triggered: {alerts}
    
    📈 RISK ANALYSIS
    ────────────────────────────────────────────────────
    Safe Zone (<30%):      {safe} frames ({safe/len(scores)*100:.1f}%)
    Warning Zone (30-60%): {warning} frames ({warning/len(scores)*100:.1f}%)
    High Risk (>60%):      {risk} frames ({risk/len(scores)*100:.1f}%)
    
    📊 DROWSINESS SCORE
    ────────────────────────────────────────────────────
    Average Score: {np.mean(scores):.1f}%
    Maximum Score: {np.max(scores):.1f}%
    Minimum Score: {np.min(scores):.1f}%
    
    👁 EYE METRICS
    ────────────────────────────────────────────────────
    Average EAR: {np.mean(ears):.3f}
    Minimum EAR: {np.min(ears):.3f}
    
    ════════════════════════════════════════════════════
    Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    """
    
    ax4.text(0.05, 0.95, stats, fontsize=9, fontfamily='monospace',
            verticalalignment='top', transform=ax4.transAxes)
    
    plt.tight_layout()
    
    os.makedirs('reports', exist_ok=True)
    report_path = f"reports/report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(report_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    print(f"\n✅ Report saved: {report_path}")
    return report_path

# ==================== MAIN PROGRAM ====================
def main():
    print("\n" + "="*60)
    print("🚗 DRIVER DROWSINESS DETECTION SYSTEM")
    print("="*60)
    print(f"📧 Alerts will be sent to: {RECEIVER_EMAIL}")
    print("\n🎮 CONTROLS:")
    print("   'q' - Quit and generate report")
    print("   's' - Take screenshot")
    print("   't' - Test alarm and voice")
    print("   'e' - Test email")
    print("\n💡 HOW TO TEST:")
    print("   1. Close your eyes for 2 seconds")
    print("   2. You will hear: LOUD ALARM + VOICE: 'Wake up! You are feeling drowsy!'")
    print("   3. Email will be sent with screenshot")
    print("   4. Press 'q' to see report with graphs")
    print("="*60)
    
    # Create directories
    os.makedirs("screenshots", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    
    # Initialize log file
    if not os.path.exists('drowsiness_log.csv'):
        with open('drowsiness_log.csv', 'w') as f:
            f.write("timestamp,event_type,details\n")
    
    # Start camera
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    if not cap.isOpened():
        print("❌ Camera not found!")
        return
    
    # Variables
    eye_closed_frames = 0
    drowsy_alerts = 0
    last_alert_time = 0
    last_email_time = 0
    alarm_active = False
    
    # History for report
    scores_history = []
    ears_history = []
    
    session_start = time.time()
    
    print("\n✅ System ready! Camera is ON...")
    print("😊 Keep eyes open for normal mode")
    print("😴 Close eyes to test drowsiness detection\n")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Camera error!")
            break
        
        frame = cv2.resize(frame, (640, 480))
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)
        
        # Default values
        ear = 0.35
        drowsy_score = 0
        eyes_open = True
        
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # Calculate EAR
                ear_left = eye_aspect_ratio(face_landmarks.landmark, LEFT_EYE, w, h)
                ear_right = eye_aspect_ratio(face_landmarks.landmark, RIGHT_EYE, w, h)
                ear = (ear_left + ear_right) / 2.0
                
                # Calculate drowsiness score
                if ear < EAR_THRESHOLD:
                    drowsy_score = int(min(100, (EAR_THRESHOLD - ear) * 400))
                else:
                    drowsy_score = int(max(0, (EAR_THRESHOLD - ear) * 200))
                drowsy_score = max(0, min(100, drowsy_score))
                
                # Check if eyes are closed
                if ear < EAR_THRESHOLD:
                    eye_closed_frames += 1
                    if eye_closed_frames >= CONSECUTIVE_FRAMES:
                        eyes_open = False
                else:
                    eye_closed_frames = max(0, eye_closed_frames - 1)
                
                # Store history
                scores_history.append(drowsy_score)
                ears_history.append(ear)
                
                # Keep last 500 frames
                if len(scores_history) > 500:
                    scores_history.pop(0)
                    ears_history.pop(0)
                
                # ==================== ALERT LOGIC ====================
                current_time = time.time()
                
                if not eyes_open:
                    if not alarm_active:
                        print(f"\n😴 DROWSINESS DETECTED! Score: {drowsy_score}%")
                        
                        # Play LOUD alarm sound
                        play_alarm()
                        alarm_active = True
                        
                        # Voice alert - WAKE UP MESSAGE
                        speak_alert("WAKE UP! You are feeling drowsy! Please stop and rest!")
                        
                        # Take screenshot
                        screenshot = f"screenshots/alert_{int(time.time())}.jpg"
                        cv2.imwrite(screenshot, frame)
                        
                        # Log event
                        log_event("DROWSINESS", f"Score: {drowsy_score}%, EAR: {ear:.3f}")
                        
                        # Update alert counter
                        if current_time - last_alert_time > ALERT_COOLDOWN:
                            drowsy_alerts += 1
                            last_alert_time = current_time
                        
                        # Send email
                        if current_time - last_email_time > EMAIL_COOLDOWN:
                            threading.Thread(target=send_email_alert, 
                                           args=(drowsy_score, screenshot),
                                           daemon=True).start()
                            last_email_time = current_time
                    
                    # Visual alert on screen
                    cv2.putText(frame, "⚠️ DROWSY! PLEASE WAKE UP! ⚠️", (100, 300),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
                    cv2.rectangle(frame, (0, 0), (640, 480), (0, 0, 255), 8)
                    
                else:
                    if alarm_active:
                        stop_alarm()
                        alarm_active = False
        
        # Display metrics (clean - no symbols)
        if not eyes_open:
            status = "DROWSY - ALARM ACTIVE"
            status_color = (0, 0, 255)
        elif drowsy_score > 50:
            status = "WARNING"
            status_color = (0, 255, 255)
        else:
            status = "SAFE"
            status_color = (0, 255, 0)
        
        cv2.putText(frame, f"Status: {status}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
        cv2.putText(frame, f"Drowsiness Score: {drowsy_score}%", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
        
        # Progress bar
        bar_x, bar_y = 10, 90
        bar_w, bar_h = 200, 20
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), 
                     (255, 255, 255), 1)
        fill_w = int((drowsy_score / 100) * bar_w)
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h), 
                     status_color, -1)
        
        # Session info
        elapsed = time.time() - session_start
        cv2.putText(frame, f"Alerts: {drowsy_alerts}", (10, 125),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        cv2.putText(frame, f"Time: {int(elapsed//60)}:{int(elapsed%60):02d}", (10, 150),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        
        # Show frame
        cv2.imshow("Driver Drowsiness Detection System", frame)
        
        # Handle keys
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            screenshot = f"screenshots/manual_{int(time.time())}.jpg"
            cv2.imwrite(screenshot, frame)
            print(f"📸 Screenshot saved")
        elif key == ord('t'):
            print("\n🔊 Testing alarm and voice...")
            play_alarm()
            speak_alert("WAKE UP! This is a test alert!")
            time.sleep(3)
            stop_alarm()
            print("✅ Test complete")
        elif key == ord('e'):
            print("\n📧 Testing email...")
            screenshot = f"screenshots/test_{int(time.time())}.jpg"
            cv2.imwrite(screenshot, frame)
            send_email_alert(85, screenshot)
    
    # Cleanup
    stop_alarm()
    cap.release()
    cv2.destroyAllWindows()
    
    # Generate final report
    elapsed = time.time() - session_start
    print("\n" + "="*60)
    print("📊 GENERATING SESSION REPORT")
    print("="*60)
    
    if scores_history:
        report_path = generate_report(scores_history, ears_history, 
                                      drowsy_alerts, elapsed)
        print(f"\n📈 SESSION SUMMARY")
        print("="*60)
        print(f"Duration: {elapsed:.1f} seconds")
        print(f"Frames Analyzed: {len(scores_history)}")
        print(f"Drowsy Alerts: {drowsy_alerts}")
        print(f"Average Score: {np.mean(scores_history):.1f}%")
        print(f"Max Score: {np.max(scores_history):.1f}%")
        print(f"Min EAR: {np.min(ears_history):.3f}")
        print("="*60)
        print(f"\n✅ Report saved in 'reports' folder")
        print(f"📧 Check {RECEIVER_EMAIL} for email alerts")
        print("\n🎉 System test complete! Press any key to exit.")
    else:
        print("⚠️ No face detected. Please ensure good lighting.")

if __name__ == "__main__":
    main()