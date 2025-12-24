#!/usr/bin/env python3
"""
🎅 CAPTURE SANTA - Web App 🎄
Arav & Sanya's Santa Tracking System - Web Interface
"""

from flask import Flask, render_template, request, jsonify, send_file, Response
import cv2
import numpy as np
import os
import base64
import json
from datetime import datetime
import time
import threading
from io import BytesIO

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'Santa_Evidence'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max

# Global variables for motion detection state
motion_detector_state = {
    'recording': False,
    'video_writer': None,
    'motion_detected': False,
    'previous_frame': None,
    'recording_start_time': None,
    'motion_stop_time': None,
    'recording_buffer': 5,  # seconds
    'lock': threading.Lock()
}

def create_evidence_folder():
    """Create the Santa_Evidence folder if it doesn't exist"""
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    return app.config['UPLOAD_FOLDER']

def get_timestamp():
    """Get current timestamp in format suitable for filename"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def format_size(size_bytes):
    """Convert bytes to human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"

def parse_timestamp(filename):
    """Extract timestamp from filename"""
    try:
        parts = filename.replace('.webm', '').replace('.mp4', '').split('_')
        if len(parts) >= 5:
            date_part = parts[3]
            time_part = parts[4]
            dt = datetime.strptime(f"{date_part}_{time_part}", "%Y%m%d_%H%M%S")
            return dt.strftime("%B %d, %Y at %I:%M:%S %p")
    except:
        pass
    return "Unknown date"

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/library')
def library():
    """Evidence library page"""
    return render_template('library.html')

@app.route('/player/<filename>')
def player(filename):
    """Video player page"""
    return render_template('player.html', filename=filename)

@app.route('/api/motion-detect', methods=['POST'])
def motion_detect():
    """Process frame for motion detection"""
    try:
        data = request.json
        image_data = data.get('image')
        
        if not image_data:
            return jsonify({'error': 'No image data'}), 400
        
        # Decode base64 image
        header, encoded = image_data.split(',', 1)
        image_bytes = base64.b64decode(encoded)
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return jsonify({'error': 'Could not decode image'}), 400
        
        # Motion detection parameters
        threshold_value = 30
        min_contour_area = 500
        dilation_kernel = np.ones((5, 5), np.uint8)
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)
        
        with motion_detector_state['lock']:
            previous_frame = motion_detector_state['previous_frame']
            
            if previous_frame is None:
                motion_detector_state['previous_frame'] = gray
                return jsonify({
                    'motion': False,
                    'bbox': None,
                    'recording': False
                })
            
            # Calculate difference
            frame_delta = cv2.absdiff(previous_frame, gray)
            thresh = cv2.threshold(frame_delta, threshold_value, 255, cv2.THRESH_BINARY)[1]
            thresh = cv2.dilate(thresh, dilation_kernel, iterations=2)
            
            contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            motion_found = False
            largest_contour = None
            max_area = 0
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > min_contour_area:
                    motion_found = True
                    if area > max_area:
                        max_area = area
                        largest_contour = contour
            
            bbox = None
            if largest_contour is not None:
                x, y, w, h = cv2.boundingRect(largest_contour)
                bbox = {'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h)}
            
            motion_detector_state['previous_frame'] = gray
            
            return jsonify({
                'motion': motion_found,
                'bbox': bbox,
                'recording': motion_detector_state['recording']
            })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/record-start', methods=['POST'])
def record_start():
    """Start recording (client-side recording, this is just for state)"""
    with motion_detector_state['lock']:
        motion_detector_state['recording'] = True
        motion_detector_state['recording_start_time'] = time.time()
    return jsonify({'status': 'recording_started'})

@app.route('/api/record-stop', methods=['POST'])
def record_stop():
    """Stop recording"""
    with motion_detector_state['lock']:
        motion_detector_state['recording'] = False
        motion_detector_state['motion_detected'] = False
    return jsonify({'status': 'recording_stopped'})

@app.route('/api/library', methods=['GET'])
def get_library():
    """Get list of evidence videos"""
    evidence_folder = create_evidence_folder()
    files = []
    
    for filename in os.listdir(evidence_folder):
        if filename.endswith(('.webm', '.mp4', '.avi')):
            filepath = os.path.join(evidence_folder, filename)
            file_size = os.path.getsize(filepath)
            files.append({
                'filename': filename,
                'size': format_size(file_size),
                'size_bytes': file_size,
                'date': parse_timestamp(filename),
                'url': f'/api/video/{filename}'
            })
    
    files.sort(key=lambda x: x['filename'], reverse=True)
    return jsonify({'videos': files})

@app.route('/api/video/<filename>')
def serve_video(filename):
    """Serve video file"""
    evidence_folder = create_evidence_folder()
    filepath = os.path.join(evidence_folder, filename)
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404
    
    return send_file(filepath, mimetype='video/webm', as_attachment=False)

@app.route('/api/upload', methods=['POST'])
def upload_video():
    """Handle video upload from client"""
    try:
        if 'video' not in request.files:
            return jsonify({'error': 'No video file'}), 400
        
        file = request.files['video']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Generate filename with timestamp
        timestamp = get_timestamp()
        filename = f"ARAV_SANYA_EVIDENCE_{timestamp}.webm"
        filepath = os.path.join(create_evidence_folder(), filename)
        
        file.save(filepath)
        
        return jsonify({
            'status': 'success',
            'filename': filename,
            'message': f'Video saved as {filename}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    create_evidence_folder()
    print("\n" + "="*70)
    print("🎅 CAPTURE SANTA - Web App Starting 🎄")
    print("="*70)
    print("\n✅ Server starting at http://127.0.0.1:5000")
    print("📱 Open your browser and navigate to: http://127.0.0.1:5000")
    print("💡 Press Ctrl+C to stop the server\n")
    app.run(debug=True, host='127.0.0.1', port=5000)

