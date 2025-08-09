#!/usr/bin/env python3
"""
Manual Video Library Setup Guide

This script provides step-by-step instructions for setting up your video library
from Google Drive or local files.
"""

import os
import shutil
from pathlib import Path

def setup_library_structure():
    """Create the basic library structure"""
    library_path = "./video_library"
    niches = ['tech', 'lifestyle', 'education', 'business', 'fitness', 'cooking', 'travel', 'gaming']
    
    print("Creating video library structure...")
    for niche in niches:
        niche_path = os.path.join(library_path, niche)
        os.makedirs(niche_path, exist_ok=True)
        print(f"✓ Created: {niche_path}")
    
    return library_path

def scan_and_organize_local_videos(source_path, target_niche="tech"):
    """Scan a local directory and organize videos"""
    if not os.path.exists(source_path):
        print(f"✗ Source path doesn't exist: {source_path}")
        return 0
    
    library_path = "./video_library"
    target_path = os.path.join(library_path, target_niche)
    os.makedirs(target_path, exist_ok=True)
    
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v'}
    count = 0
    
    print(f"\nScanning: {source_path}")
    print(f"Target niche: {target_niche}")
    print("-" * 40)
    
    for root, dirs, files in os.walk(source_path):
        for file in files:
            file_lower = file.lower()
            if any(file_lower.endswith(ext) for ext in video_extensions):
                src = os.path.join(root, file)
                
                # Clean filename
                clean_name = clean_filename(file)
                dst = os.path.join(target_path, clean_name)
                
                # Handle duplicates
                counter = 1
                base_name, ext = os.path.splitext(clean_name)
                while os.path.exists(dst):
                    dst = os.path.join(target_path, f"{base_name}_{counter}{ext}")
                    counter += 1
                
                try:
                    shutil.copy2(src, dst)
                    file_size = os.path.getsize(dst) / (1024 * 1024)  # MB
                    print(f"✓ {os.path.basename(dst)} ({file_size:.1f} MB)")
                    count += 1
                except Exception as e:
                    print(f"✗ Failed to copy {file}: {e}")
    
    return count

def clean_filename(filename):
    """Clean filename for better organization"""
    import re
    name, ext = os.path.splitext(filename)
    # Remove special characters, keep alphanumeric, underscore, hyphen, space
    clean_name = re.sub(r'[^a-zA-Z0-9_\-\s]', '', name)
    # Replace multiple spaces with single underscore
    clean_name = re.sub(r'\s+', '_', clean_name.strip())
    return f"{clean_name}{ext}"

def show_google_drive_instructions():
    """Show instructions for Google Drive setup"""
    print("\n" + "=" * 60)
    print("GOOGLE DRIVE SETUP INSTRUCTIONS")
    print("=" * 60)
    print("\nSince your link is a Google Drive folder, here's how to set it up:")
    print("\n1. DOWNLOAD FROM GOOGLE DRIVE:")
    print("   • Go to your Google Drive folder")
    print("   • Select all video files (Ctrl+A or Cmd+A)")
    print("   • Right-click and choose 'Download'")
    print("   • Google Drive will create a ZIP file for you")
    print("   • Download the ZIP file to your computer")
    
    print("\n2. EXTRACT THE ZIP:")
    print("   • Extract the ZIP file to a folder (e.g., C:\\Downloads\\videos)")
    print("   • Note the folder path where you extracted the videos")
    
    print("\n3. RUN THIS SCRIPT AGAIN:")
    print("   • Choose option 2 (Local directory)")
    print("   • Provide the path where you extracted the videos")
    
    print("\n4. ALTERNATIVE - MANUAL COPY:")
    print("   • Copy your video files directly to:")
    print("     ./video_library/[niche_name]/")
    print("   • Supported formats: MP4, AVI, MOV, MKV, WMV, FLV, WEBM")
    
    print("\n" + "=" * 60)

def show_current_library_status():
    """Show current library status"""
    library_path = "./video_library"
    
    print("\n" + "=" * 50)
    print("CURRENT LIBRARY STATUS")
    print("=" * 50)
    
    if not os.path.exists(library_path):
        print("✗ Video library not found")
        return
    
    total_videos = 0
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v'}
    
    for niche in os.listdir(library_path):
        niche_path = os.path.join(library_path, niche)
        if os.path.isdir(niche_path):
            videos = [f for f in os.listdir(niche_path) 
                     if any(f.lower().endswith(ext) for ext in video_extensions)]
            video_count = len(videos)
            total_videos += video_count
            
            status = "✓" if video_count > 0 else "✗"
            print(f"{status} {niche}: {video_count} videos")
            
            if video_count > 0 and video_count <= 5:
                for video in videos[:5]:
                    print(f"    • {video}")
            elif video_count > 5:
                for video in videos[:3]:
                    print(f"    • {video}")
                print(f"    ... and {video_count - 3} more")
    
    print(f"\nTotal videos: {total_videos}")
    
    if total_videos == 0:
        print("\n⚠️  No videos found in library. Add some videos to get started!")
    else:
        print(f"\n✅ Library ready! You can now use the JSON2Video API.")

def main():
    print("Manual Video Library Setup Guide")
    print("=" * 40)
    
    # Create library structure
    library_path = setup_library_structure()
    
    print("\nChoose setup method:")
    print("1. Show Google Drive instructions")
    print("2. Organize videos from local directory")
    print("3. Show current library status")
    print("4. Exit")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == '1':
        show_google_drive_instructions()
        
    elif choice == '2':
        source_path = input("\nEnter path to directory with videos: ").strip()
        if source_path:
            print("\nAvailable niches: tech, lifestyle, education, business, fitness, cooking, travel, gaming")
            niche = input("Enter target niche (default: tech): ").strip().lower()
            if not niche:
                niche = "tech"
            
            count = scan_and_organize_local_videos(source_path, niche)
            
            if count > 0:
                print(f"\n✅ Successfully organized {count} videos into '{niche}' niche!")
                print(f"\nNext steps:")
                print("1. Start the server: python app.py")
                print("2. Test the API: python test_json2video.py")
                print(f"3. Use niche '{niche}' in your API requests")
            else:
                print("\n❌ No videos found or organized.")
    
    elif choice == '3':
        show_current_library_status()
        
    elif choice == '4':
        print("Goodbye!")
        return
    
    else:
        print("Invalid choice.")
        return
    
    # Show final status
    show_current_library_status()
    
    # Ask if user wants to test
    if input("\nWould you like to test the API now? (y/n): ").strip().lower() == 'y':
        print("\nRunning API test...")
        os.system("python test_json2video.py")

if __name__ == "__main__":
    main()