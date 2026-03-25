"""
dashboard_server.py - Web server that serves real data from your drowsiness detection
Run this after main.py to see live updates in the dashboard
"""

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import os
import json
import re
from datetime import datetime, timedelta
import threading
import time

app = Flask(__name__)
CORS(app)

# Store latest data
latest_data = {
    'scores': [],
    'ears': [],
    'timestamps': [],
    'alerts': [],
    'stats': {}
}

def parse_log_file():
    """Read and parse the actual drowsiness_log.csv file"""
    data = {
        'scores': [],
        'ears': [],
        'timestamps': [],
        'alerts': [],
        'events': []
    }
    
    if not os.path.exists('drowsiness_log.csv'):
        print("⚠️ Log file not found. Run main.py first to generate data.")
        return data
    
    try:
        with open('drowsiness_log.csv', 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
            # Skip header if exists
            start_idx = 0
            if lines and 'timestamp' in lines[0].lower():
                start_idx = 1
            
            for line in lines[start_idx:]:
                line = line.strip()
                if not line:
                    continue
                
                parts = line.split(',')
                if len(parts) >= 3:
                    timestamp = parts[0]
                    event_type = parts[1]
                    details = parts[2]
                    
                    # Extract score
                    score = None
                    ear = None
                    
                    score_match = re.search(r'Score:\s*(\d+)%', details)
                    if score_match:
                        score = int(score_match.group(1))
                    
                    ear_match = re.search(r'EAR:\s*([0-9.]+)', details)
                    if ear_match:
                        ear = float(ear_match.group(1))
                    
                    data['scores'].append(score if score else 0)
                    data['ears'].append(ear if ear else 0.30)
                    data['timestamps'].append(timestamp)
                    
                    if event_type == 'DROWSINESS':
                        data['alerts'].append({
                            'time': timestamp,
                            'score': score,
                            'ear': ear,
                            'details': details
                        })
                    
                    data['events'].append(event_type)
            
            # Keep last 100 points
            data['scores'] = data['scores'][-100:]
            data['ears'] = data['ears'][-100:]
            data['timestamps'] = data['timestamps'][-100:]
            data['alerts'] = data['alerts'][-20:]  # Keep last 20 alerts
            
            print(f"✅ Loaded {len(data['scores'])} data points from log file")
            
    except Exception as e:
        print(f"❌ Error reading log: {e}")
    
    return data

def calculate_stats(data):
    """Calculate statistics from data"""
    stats = {}
    
    if data['scores']:
        scores = [s for s in data['scores'] if s is not None]
        if scores:
            stats['avg_score'] = sum(scores) / len(scores)
            stats['max_score'] = max(scores)
            stats['min_score'] = min(scores)
            stats['safe_percent'] = (sum(1 for s in scores if s < 30) / len(scores)) * 100
            stats['warning_percent'] = (sum(1 for s in scores if 30 <= s < 60) / len(scores)) * 100
            stats['risk_percent'] = (sum(1 for s in scores if s >= 60) / len(scores)) * 100
        else:
            stats['avg_score'] = 0
            stats['max_score'] = 0
            stats['min_score'] = 0
            stats['safe_percent'] = 0
            stats['warning_percent'] = 0
            stats['risk_percent'] = 0
    else:
        stats['avg_score'] = 0
        stats['max_score'] = 0
        stats['min_score'] = 0
        stats['safe_percent'] = 0
        stats['warning_percent'] = 0
        stats['risk_percent'] = 0
    
    if data['ears']:
        ears = [e for e in data['ears'] if e is not None]
        if ears:
            stats['avg_ear'] = sum(ears) / len(ears)
            stats['min_ear'] = min(ears)
            stats['max_ear'] = max(ears)
        else:
            stats['avg_ear'] = 0.30
            stats['min_ear'] = 0.30
            stats['max_ear'] = 0.30
    else:
        stats['avg_ear'] = 0.30
        stats['min_ear'] = 0.30
        stats['max_ear'] = 0.30
    
    stats['total_events'] = len(data['scores'])
    stats['drowsy_count'] = len(data['alerts'])
    
    # Calculate duration
    if data['timestamps'] and len(data['timestamps']) > 1:
        try:
            first = datetime.strptime(data['timestamps'][0], "%Y-%m-%d %H:%M:%S")
            last = datetime.strptime(data['timestamps'][-1], "%Y-%m-%d %H:%M:%S")
            duration_seconds = (last - first).total_seconds()
            stats['duration_minutes'] = duration_seconds / 60
        except:
            stats['duration_minutes'] = len(data['scores']) / 30
    else:
        stats['duration_minutes'] = len(data['scores']) / 30
    
    # Risk assessment
    if stats.get('risk_percent', 0) > 30:
        stats['risk_level'] = 'HIGH RISK'
        stats['risk_color'] = '#e74c3c'
        stats['risk_message'] = 'CRITICAL! Driver needs immediate rest!'
    elif stats.get('risk_percent', 0) > 15 or stats.get('drowsy_count', 0) > 5:
        stats['risk_level'] = 'MODERATE RISK'
        stats['risk_color'] = '#f39c12'
        stats['risk_message'] = 'Warning! Driver showing signs of fatigue.'
    else:
        stats['risk_level'] = 'LOW RISK'
        stats['risk_color'] = '#2ecc71'
        stats['risk_message'] = 'Driver is alert and safe.'
    
    # Current status (last data point)
    if data['scores']:
        last_score = data['scores'][-1]
        if last_score < 30:
            stats['current_status'] = 'SAFE'
            stats['current_color'] = '#2ecc71'
            stats['current_icon'] = '🟢'
        elif last_score < 60:
            stats['current_status'] = 'WARNING'
            stats['current_color'] = '#f39c12'
            stats['current_icon'] = '🟡'
        else:
            stats['current_status'] = 'DROWSY'
            stats['current_color'] = '#e74c3c'
            stats['current_icon'] = '🔴'
        stats['current_score'] = last_score
    else:
        stats['current_status'] = 'WAITING'
        stats['current_color'] = '#95a5a6'
        stats['current_icon'] = '⚪'
        stats['current_score'] = 0
    
    return stats

@app.route('/api/data')
def get_data():
    """API endpoint to get all data"""
    data = parse_log_file()
    stats = calculate_stats(data)
    
    return jsonify({
        'scores': data['scores'],
        'ears': data['ears'],
        'timestamps': data['timestamps'],
        'alerts': data['alerts'],
        'events': data['events'],
        'stats': stats,
        'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })

@app.route('/')
def index():
    """Serve the dashboard HTML"""
    return send_from_directory('.', 'drowsiness_dashboard.html')

@app.route('/dashboard')
def dashboard():
    """Alternative dashboard route"""
    return send_from_directory('.', 'drowsiness_dashboard.html')

def main():
    print("\n" + "="*60)
    print("🚗 DRIVER DROWSINESS DETECTION - WEB DASHBOARD SERVER")
    print("="*60)
    print("\n📡 Starting web server...")
    print("🌐 Dashboard will be available at: http://localhost:5000")
    print("\n⚠️ Make sure you've run main.py first to generate data!")
    print("="*60)
    print("\n🎮 Controls:")
    print("   - Open browser to: http://localhost:5000")
    print("   - Press Ctrl+C to stop server")
    print("="*60)
    
    # Start server
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)

if __name__ == '__main__':
    main()