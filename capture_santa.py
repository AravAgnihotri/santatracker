#!/usr/bin/env python3
"""
🎅 CAPTURE SANTA 🎄
Arav & Sanya's Complete Santa Tracking System
Motion-activated security camera with evidence library and video player
"""

import cv2
import numpy as np
import os
import sys
import subprocess
from datetime import datetime
import time

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def print_festive_banner():
    """Print festive ASCII art banner"""
    print("\n" + "="*70)
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║          🎅🎄 CAPTURE SANTA 🎄🎅                              ║
    ║                                                               ║
    ║          Arav & Sanya's Santa Tracking System                ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    print("="*70 + "\n")

def create_evidence_folder():
    """Create the Santa_Evidence folder if it doesn't exist"""
    folder_name = "Santa_Evidence"
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        print(f"📁 Created folder: {folder_name}/")
    return folder_name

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
        parts = filename.replace('.avi', '').replace('.mp4', '').replace('.mov', '').split('_')
        if len(parts) >= 5:
            date_part = parts[3]
            time_part = parts[4]
            dt = datetime.strptime(f"{date_part}_{time_part}", "%Y%m%d_%H%M%S")
            return dt.strftime("%B %d, %Y at %I:%M:%S %p")
    except:
        pass
    return "Unknown date"

# ============================================================================
# MAIN MENU
# ============================================================================

def show_main_menu():
    """Display the main menu"""
    print("\n" + "🎄"*35)
    print(" " * 15 + "MAIN MENU" + " " * 15)
    print("🎄"*35 + "\n")
    print("  1. 🎥 Start Santa Tracker (Motion Detection)")
    print("  2. 📚 View Evidence Library")
    print("  3. 📁 Open Evidence Folder")
    print("  4. 🎬 Play Evidence Video (Capture Santa Player)")
    print("  5. ❌ Exit")
    print("\n" + "🎄"*35 + "\n")

def get_user_choice():
    """Get user menu choice"""
    try:
        choice = input("🎅 Enter your choice (1-5): ").strip()
        return choice
    except (EOFError, KeyboardInterrupt):
        return '5'

# ============================================================================
# SANTA TRACKER (MOTION DETECTION)
# ============================================================================

def run_santa_tracker():
    """Run the motion-activated Santa tracker"""
    print("\n🎥 Starting Santa Tracker...")
    print("="*70)
    
    evidence_folder = create_evidence_folder()
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ ERROR: Could not open camera. Please check your camera connection.")
        input("\nPress Enter to return to menu...")
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    previous_frame = None
    recording = False
    video_writer = None
    motion_detected = False
    motion_stop_time = None
    recording_start_time = None
    
    threshold_value = 30
    min_contour_area = 500
    dilation_kernel = np.ones((5, 5), np.uint8)
    RECORDING_BUFFER_SECONDS = 5
    
    print("✅ Camera ready! Watching for Santa...")
    print("💡 Press 'q' to quit and return to menu\n")
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ ERROR: Could not read frame from camera.")
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (21, 21), 0)
            
            if previous_frame is None:
                previous_frame = gray
                continue
            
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
            
            current_time = time.time()
            
            if motion_found:
                motion_detected = True
                motion_stop_time = None
                
                if not recording:
                    timestamp = get_timestamp()
                    filename = os.path.join(evidence_folder, f"ARAV_SANYA_EVIDENCE_{timestamp}.avi")
                    
                    # Initialize video writer (using MJPG codec - QuickTime compatible)
                    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
                    video_writer = cv2.VideoWriter(filename, fourcc, fps, (width, height))
                    
                    recording = True
                    recording_start_time = current_time
                    print(f"🎬 RECORDING STARTED: {filename}")
                
                if largest_contour is not None:
                    x, y, w, h = cv2.boundingRect(largest_contour)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                
                cv2.putText(frame, "SANTA DETECTED", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            else:
                if motion_detected:
                    if motion_stop_time is None:
                        motion_stop_time = current_time
                    if current_time - motion_stop_time >= RECORDING_BUFFER_SECONDS:
                        motion_detected = False
                        motion_stop_time = None
            
            if recording:
                video_writer.write(frame)
                if not motion_detected and motion_stop_time is not None:
                    if current_time - motion_stop_time >= RECORDING_BUFFER_SECONDS:
                        if video_writer is not None:
                            video_writer.release()
                            video_writer = None
                        recording = False
                        elapsed = current_time - recording_start_time
                        print(f"✅ RECORDING STOPPED (Duration: {elapsed:.1f}s)\n")
            
            previous_frame = gray
            
            cv2.imshow("🎅 Capture Santa - Tracker", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("\n⏹️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
    finally:
        if recording and video_writer is not None:
            video_writer.release()
            print("📹 Final recording saved")
        cap.release()
        cv2.destroyAllWindows()
        print("\n✅ Returned to menu\n")

# ============================================================================
# EVIDENCE LIBRARY VIEWER
# ============================================================================

def view_evidence_library():
    """Display all saved evidence videos"""
    evidence_folder = "Santa_Evidence"
    
    if not os.path.exists(evidence_folder):
        print("\n📁 No evidence folder found. No videos have been recorded yet.")
        input("\nPress Enter to return to menu...")
        return
    
    files = [f for f in os.listdir(evidence_folder) if f.endswith(('.avi', '.mp4', '.mov'))]
    
    if not files:
        print("\n📹 No evidence videos found in Santa_Evidence folder.")
        input("\nPress Enter to return to menu...")
        return
    
    files.sort(reverse=True)
    
    print("\n" + "="*70)
    print("🎅 CAPTURE SANTA - EVIDENCE LIBRARY 🎄")
    print("="*70)
    print(f"\n📹 Total Videos Found: {len(files)}\n")
    
    total_size = 0
    
    for i, filename in enumerate(files, 1):
        filepath = os.path.join(evidence_folder, filename)
        file_size = os.path.getsize(filepath)
        total_size += file_size
        file_date = parse_timestamp(filename)
        file_size_str = format_size(file_size)
        
        print(f"{i}. 📼 {filename}")
        print(f"   📅 Recorded: {file_date}")
        print(f"   💾 Size: {file_size_str}")
        print(f"   📍 Location: {filepath}")
        print()
    
    print("-"*70)
    print(f"💾 Total Storage Used: {format_size(total_size)}")
    print("="*70)
    
    input("\nPress Enter to return to menu...")

# ============================================================================
# OPEN EVIDENCE FOLDER
# ============================================================================

def open_evidence_folder():
    """Open the evidence folder in Finder"""
    evidence_folder = "Santa_Evidence"
    
    if not os.path.exists(evidence_folder):
        print(f"\n📁 Creating {evidence_folder} folder...")
        os.makedirs(evidence_folder)
    
    folder_path = os.path.abspath(evidence_folder)
    print(f"\n📂 Opening folder: {folder_path}")
    
    try:
        subprocess.run(['open', folder_path], check=True)
        print("✅ Folder opened in Finder!")
    except Exception as e:
        print(f"❌ Could not open folder: {e}")
        print(f"   You can manually navigate to: {folder_path}")
    
    input("\nPress Enter to return to menu...")

# ============================================================================
# CHRISTMAS-THEMED VIDEO PLAYER
# ============================================================================

def add_christmas_overlay(frame, recording_date="", video_num=0):
    """Add Christmas-themed overlay to video frame"""
    height, width = frame.shape[:2]
    
    # Add semi-transparent overlay at top
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (width, 80), (0, 50, 0), -1)  # Dark green background
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
    
    # Title
    cv2.putText(frame, "CAPTURE SANTA", (10, 35), 
               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
    cv2.putText(frame, "CAPTURE SANTA", (10, 35), 
               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
    
    # Recording date
    if recording_date:
        cv2.putText(frame, recording_date, (10, 70), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Add decorative border (red and green)
    cv2.rectangle(frame, (5, 85), (width-5, height-5), (0, 255, 0), 3)  # Green outer
    cv2.rectangle(frame, (8, 88), (width-8, height-8), (0, 0, 255), 2)  # Red inner
    
    # Add bottom info bar
    overlay_bottom = frame.copy()
    cv2.rectangle(overlay_bottom, (0, height-50), (width, height), (50, 0, 0), -1)  # Dark red
    cv2.addWeighted(overlay_bottom, 0.7, frame, 0.3, 0, frame)
    
    # Controls hint
    controls_text = "SPACE: Pause/Play | Q: Quit | LEFT/RIGHT: Seek | ESC: Back"
    text_size = cv2.getTextSize(controls_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
    text_x = (width - text_size[0]) // 2
    cv2.putText(frame, controls_text, (text_x, height-15), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    return frame

def play_evidence_video():
    """Christmas-themed video player for evidence videos"""
    evidence_folder = "Santa_Evidence"
    
    if not os.path.exists(evidence_folder):
        print("\n📁 No evidence folder found. No videos have been recorded yet.")
        input("\nPress Enter to return to menu...")
        return
    
    files = [f for f in os.listdir(evidence_folder) if f.endswith(('.avi', '.mp4', '.mov'))]
    
    if not files:
        print("\n📹 No evidence videos found in Santa_Evidence folder.")
        input("\nPress Enter to return to menu...")
        return
    
    files.sort(reverse=True)
    
    print("\n" + "🎄"*35)
    print(" " * 10 + "SELECT VIDEO TO PLAY" + " " * 10)
    print("🎄"*35 + "\n")
    
    for i, filename in enumerate(files, 1):
        file_date = parse_timestamp(filename)
        print(f"  {i}. {filename}")
        print(f"     📅 {file_date}\n")
    
    try:
        choice = input(f"🎬 Select video (1-{len(files)}) or '0' to cancel: ").strip()
        
        if choice == '0':
            return
        
        video_index = int(choice) - 1
        if video_index < 0 or video_index >= len(files):
            print("❌ Invalid selection.")
            input("\nPress Enter to return to menu...")
            return
        
        selected_file = files[video_index]
        filepath = os.path.join(evidence_folder, selected_file)
        recording_date = parse_timestamp(selected_file)
        
        print(f"\n🎬 Loading: {selected_file}")
        print("="*70)
        
        cap = cv2.VideoCapture(filepath)
        
        if not cap.isOpened():
            print("❌ ERROR: Could not open video file.")
            print("   This file may be corrupted or in an unsupported format.")
            input("\nPress Enter to return to menu...")
            return
        
        # Try to read first frame to verify file is not corrupted
        ret, test_frame = cap.read()
        if not ret or test_frame is None:
            cap.release()
            print("❌ ERROR: Video file appears to be corrupted or incomplete.")
            print("   (File exists but cannot read video stream)")
            input("\nPress Enter to return to menu...")
            return
        
        # Reset to beginning after test read
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        print(f"✅ Video loaded! Duration: {duration:.1f} seconds")
        print("💡 Controls: SPACE (pause/play), LEFT/RIGHT (seek), Q (quit)\n")
        
        paused = False
        frame_pos = 0
        
        while True:
            if not paused:
                ret, frame = cap.read()
                if not ret:
                    # Loop video
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                frame_pos = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
            else:
                ret = True
            
            if ret:
                # Add Christmas overlay
                frame = add_christmas_overlay(frame, recording_date)
                
                # Show current time
                current_time = frame_pos / fps if fps > 0 else 0
                time_text = f"Time: {int(current_time//60)}:{int(current_time%60):02d} / {int(duration//60)}:{int(duration%60):02d}"
                cv2.putText(frame, time_text, (10, frame.shape[0] - 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                cv2.imshow("🎅 Capture Santa - Video Player", frame)
            
            key = cv2.waitKey(30) & 0xFF
            
            if key == ord('q') or key == 27:  # Q or ESC
                break
            elif key == ord(' '):  # SPACE
                paused = not paused
            elif key == 81 or key == 2:  # LEFT arrow
                new_pos = max(0, frame_pos - int(fps * 5))  # Jump back 5 seconds
                cap.set(cv2.CAP_PROP_POS_FRAMES, new_pos)
            elif key == 83 or key == 3:  # RIGHT arrow
                new_pos = min(total_frames - 1, frame_pos + int(fps * 5))  # Jump forward 5 seconds
                cap.set(cv2.CAP_PROP_POS_FRAMES, new_pos)
        
        cap.release()
        cv2.destroyAllWindows()
        print("\n✅ Video player closed\n")
        
    except ValueError:
        print("❌ Invalid input. Please enter a number.")
        input("\nPress Enter to return to menu...")
    except Exception as e:
        print(f"❌ Error playing video: {e}")
        input("\nPress Enter to return to menu...")

# ============================================================================
# MAIN PROGRAM
# ============================================================================

def main():
    """Main program loop"""
    print_festive_banner()
    
    while True:
        show_main_menu()
        choice = get_user_choice()
        
        if choice == '1':
            run_santa_tracker()
        elif choice == '2':
            view_evidence_library()
        elif choice == '3':
            open_evidence_folder()
        elif choice == '4':
            play_evidence_video()
        elif choice == '5':
            print("\n🎄 Thank you for using Capture Santa! 🎅")
            print("   Happy holidays, Arav & Sanya! 🎄\n")
            break
        else:
            print("\n❌ Invalid choice. Please enter 1-5.")
            time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🎄 Thank you for using Capture Santa! 🎅\n")
        sys.exit(0)

