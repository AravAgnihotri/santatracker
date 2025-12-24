#!/usr/bin/env python3
"""
Arav & Sanya's Santa Tracker
Motion-activated security camera that detects and records Santa!
"""

import cv2
import numpy as np
import os
from datetime import datetime
import time

def print_festive_message():
    """Print a festive ASCII art welcome message"""
    print("\n" + "="*60)
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║      🎅 ARAV & SANYA'S SANTA TRACKER 🎄              ║
    ║                                                       ║
    ║        Watching for Santa's arrival...               ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    print("="*60 + "\n")

def create_evidence_folder():
    """Create the Santa_Evidence folder if it doesn't exist"""
    folder_name = "Santa_Evidence"
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        print(f"Created folder: {folder_name}/")
    return folder_name

def get_timestamp():
    """Get current timestamp in format suitable for filename"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def main():
    # Print festive message
    print_festive_message()
    
    # Create evidence folder
    evidence_folder = create_evidence_folder()
    
    # Initialize camera (0 is usually the default webcam)
    print("Initializing camera...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("ERROR: Could not open camera. Please check your camera connection.")
        return
    
    # Set camera properties for better performance
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    # Get frame dimensions
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    # Initialize variables for motion detection
    previous_frame = None
    recording = False
    video_writer = None
    motion_detected = False
    motion_stop_time = None
    recording_start_time = None
    
    # Motion detection parameters (tuned to ignore bugs, catch people)
    threshold_value = 30  # Threshold for binary image
    min_contour_area = 500  # Minimum area to consider as motion (ignores small bugs)
    dilation_kernel = np.ones((5, 5), np.uint8)  # For noise reduction
    
    # Recording buffer (5 seconds after motion stops)
    RECORDING_BUFFER_SECONDS = 5
    
    print("🎥 Camera ready! Watching for Santa...")
    print("Press 'q' to quit\n")
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("ERROR: Could not read frame from camera.")
                break
            
            # Convert to grayscale for motion detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (21, 21), 0)
            
            # Initialize previous frame on first iteration
            if previous_frame is None:
                previous_frame = gray
                continue
            
            # Calculate absolute difference between current and previous frame
            frame_delta = cv2.absdiff(previous_frame, gray)
            
            # Apply threshold to get binary image
            thresh = cv2.threshold(frame_delta, threshold_value, 255, cv2.THRESH_BINARY)[1]
            
            # Dilate the thresholded image to fill in holes
            thresh = cv2.dilate(thresh, dilation_kernel, iterations=2)
            
            # Find contours
            contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Check for significant motion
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
            
            current_time = time.time()
            
            # Handle motion detection state
            if motion_found:
                motion_detected = True
                motion_stop_time = None  # Reset stop time while motion continues
                
                # Start recording if not already recording
                if not recording:
                    timestamp = get_timestamp()
                    filename = os.path.join(evidence_folder, f"ARAV_SANYA_EVIDENCE_{timestamp}.avi")
                    
                    # Initialize video writer (using MJPG codec - QuickTime compatible)
                    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
                    video_writer = cv2.VideoWriter(filename, fourcc, fps, (width, height))
                    recording = True
                    recording_start_time = current_time
                    print(f"🎬 RECORDING STARTED: {filename}")
                
                # Draw red rectangle around detected motion
                if largest_contour is not None:
                    x, y, w, h = cv2.boundingRect(largest_contour)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                
                # Add "SANTA DETECTED" text
                cv2.putText(frame, "SANTA DETECTED", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            else:
                # No motion detected
                if motion_detected:
                    # Motion just stopped, start timer
                    if motion_stop_time is None:
                        motion_stop_time = current_time
                    
                    # Check if buffer time has passed
                    if current_time - motion_stop_time >= RECORDING_BUFFER_SECONDS:
                        motion_detected = False
                        motion_stop_time = None
            
            # Write frame to video if recording
            if recording:
                video_writer.write(frame)
                
                # Stop recording after buffer time if motion stopped
                if not motion_detected and motion_stop_time is not None:
                    if current_time - motion_stop_time >= RECORDING_BUFFER_SECONDS:
                        if video_writer is not None:
                            video_writer.release()
                            video_writer = None
                        recording = False
                        elapsed = current_time - recording_start_time
                        print(f"✅ RECORDING STOPPED (Duration: {elapsed:.1f}s)\n")
            
            # Update previous frame
            previous_frame = gray
            
            # Display the frame
            cv2.imshow("Arav & Sanya's Santa Tracker", frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("\n\n⏹️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
    finally:
        # Cleanup
        if recording and video_writer is not None:
            video_writer.release()
            print("📹 Final recording saved")
        
        cap.release()
        cv2.destroyAllWindows()
        print("\n👋 Santa Tracker closed. Happy holidays!\n")

if __name__ == "__main__":
    main()


