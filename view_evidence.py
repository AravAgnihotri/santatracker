#!/usr/bin/env python3
"""
Evidence Library Viewer
Displays all saved motion detection videos from Santa Tracker
"""

import os
from datetime import datetime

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
        # Extract timestamp from filename like: ARAV_SANYA_EVIDENCE_20251223_204926.avi, .mp4, or .mov
        parts = filename.replace('.avi', '').replace('.mp4', '').replace('.mov', '').split('_')
        if len(parts) >= 5:
            date_part = parts[3]  # 20251223
            time_part = parts[4]  # 204926
            
            # Parse datetime
            dt = datetime.strptime(f"{date_part}_{time_part}", "%Y%m%d_%H%M%S")
            return dt.strftime("%B %d, %Y at %I:%M:%S %p")
    except:
        pass
    return "Unknown date"

def main():
    evidence_folder = "Santa_Evidence"
    
    if not os.path.exists(evidence_folder):
        print("📁 No evidence folder found. No videos have been recorded yet.")
        return
    
    # Get all video files (.avi, .mp4, and .mov)
    files = [f for f in os.listdir(evidence_folder) if f.endswith(('.avi', '.mp4', '.mov'))]
    
    if not files:
        print("📹 No evidence videos found in Santa_Evidence folder.")
        return
    
    # Sort by filename (which includes timestamp, so it's chronological)
    files.sort(reverse=True)  # Most recent first
    
    print("\n" + "="*70)
    print("🎅 ARAV & SANYA'S SANTA TRACKER - EVIDENCE LIBRARY 🎄")
    print("="*70)
    print(f"\n📹 Total Videos Found: {len(files)}\n")
    
    total_size = 0
    
    for i, filename in enumerate(files, 1):
        filepath = os.path.join(evidence_folder, filename)
        file_size = os.path.getsize(filepath)
        total_size += file_size
        
        file_date = parse_timestamp(filename)
        file_size_str = format_size(file_size)
        
        # Get file modification time as backup
        mod_time = datetime.fromtimestamp(os.path.getmtime(filepath))
        mod_time_str = mod_time.strftime("%B %d, %Y at %I:%M:%S %p")
        
        print(f"{i}. 📼 {filename}")
        print(f"   📅 Recorded: {file_date}")
        print(f"   💾 Size: {file_size_str}")
        print(f"   📍 Location: {filepath}")
        print()
    
    print("-"*70)
    print(f"💾 Total Storage Used: {format_size(total_size)}")
    print("="*70 + "\n")
    
    # Ask if user wants to open a specific file
    if len(files) > 0:
        print("💡 Tip: You can play these videos with any video player (QuickTime, VLC, etc.)")
        print(f"   Or open the folder: open {evidence_folder}\n")

if __name__ == "__main__":
    main()

