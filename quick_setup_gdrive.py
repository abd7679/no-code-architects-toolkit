#!/usr/bin/env python3
"""
Quick Google Drive Video Library Setup

Simple script to download videos from a public Google Drive folder/file
and organize them into your video library.
"""

import os
import sys
import requests
import zipfile
import tempfile
import re
from pathlib import Path

def download_gdrive_file(file_id, destination):
    """Download a single file from Google Drive"""
    print(f"Downloading file ID: {file_id}")
    
    # Try direct download first
    url = f"https://drive.google.com/uc?export=download&id={file_id}"
    
    session = requests.Session()
    response = session.get(url, stream=True)
    
    # Handle confirmation for large files
    if 'download_warning' in response.cookies:
        params = {'id': file_id, 'confirm': response.cookies['download_warning']}
        response = session.get(url, params=params, stream=True)
    
    if response.status_code == 200:
        with open(destination, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        return True
    return False

def extract_file_id_from_url(url):
    """Extract file ID from various Google Drive URL formats"""
    patterns = [
        r'/file/d/([a-zA-Z0-9-_]+)',
        r'id=([a-zA-Z0-9-_]+)',
        r'/folders/([a-zA-Z0-9-_]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def organize_videos_simple(source_dir, niche="tech"):
    """Organize videos into the library"""
    library_path = "./video_library"
    niche_path = os.path.join(library_path, niche)
    
    # Create directories
    os.makedirs(niche_path, exist_ok=True)
    
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm'}
    count = 0
    
    for root, dirs, files in os.walk(source_dir):
        for file in files:
            if any(file.lower().endswith(ext) for ext in video_extensions):
                src = os.path.join(root, file)
                dst = os.path.join(niche_path, file)
                
                # Handle duplicates
                counter = 1
                base_name, ext = os.path.splitext(file)
                while os.path.exists(dst):
                    dst = os.path.join(niche_path, f"{base_name}_{counter}{ext}")
                    counter += 1
                
                try:
                    import shutil
                    shutil.copy2(src, dst)
                    print(f"✓ Added: {os.path.basename(dst)}")
                    count += 1
                except Exception as e:
                    print(f"✗ Failed to copy {file}: {e}")
    
    return count

def main():
    print("Quick Google Drive Video Library Setup")
    print("=" * 45)
    
    # Get the Google Drive URL
    gdrive_url = input("\nPaste your Google Drive link: ").strip()
    
    if not gdrive_url:
        print("No URL provided. Exiting.")
        return
    
    # Extract file ID
    file_id = extract_file_id_from_url(gdrive_url)
    if not file_id:
        print("✗ Could not extract file ID from URL.")
        print("Make sure your Google Drive link is public and properly formatted.")
        return
    
    print(f"Extracted file ID: {file_id}")
    
    # Ask for niche
    print("\nAvailable niches: tech, lifestyle, education, business, fitness, cooking, travel, gaming")
    niche = input("Enter niche for these videos (default: tech): ").strip().lower()
    if not niche:
        niche = "tech"
    
    # Download and process
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_file = os.path.join(temp_dir, "download")
        
        print(f"\nDownloading from Google Drive...")
        if not download_gdrive_file(file_id, temp_file):
            print("✗ Download failed. Make sure the link is public and accessible.")
            return
        
        print("✓ Download completed")
        
        # Check if it's a ZIP file
        try:
            if zipfile.is_zipfile(temp_file):
                print("Extracting ZIP file...")
                extract_dir = os.path.join(temp_dir, "extracted")
                with zipfile.ZipFile(temp_file, 'r') as zip_ref:
                    zip_ref.extractall(extract_dir)
                
                count = organize_videos_simple(extract_dir, niche)
            else:
                # Single file - check if it's a video
                video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm'}
                
                # Try to detect file type by downloading a bit more
                with open(temp_file, 'rb') as f:
                    header = f.read(12)
                
                # Simple video detection
                if b'ftyp' in header or b'\x00\x00\x00' in header[:4]:
                    # Likely a video file
                    library_path = "./video_library"
                    niche_path = os.path.join(library_path, niche)
                    os.makedirs(niche_path, exist_ok=True)
                    
                    # Generate filename
                    filename = f"video_{file_id[:8]}.mp4"
                    dst = os.path.join(niche_path, filename)
                    
                    import shutil
                    shutil.copy2(temp_file, dst)
                    print(f"✓ Added video: {filename}")
                    count = 1
                else:
                    print("✗ Downloaded file doesn't appear to be a video or ZIP.")
                    return
        
        except Exception as e:
            print(f"✗ Error processing file: {e}")
            return
    
    # Summary
    print(f"\n{'='*45}")
    if count > 0:
        print(f"✓ Successfully added {count} video(s) to '{niche}' niche!")
        print(f"\nLibrary location: ./video_library/{niche}/")
        print("\nNext steps:")
        print("1. Start the server: python app.py")
        print("2. Test with your videos: python test_json2video.py")
        print(f"3. Use niche '{niche}' in your API requests")
        
        # Show example API call
        print(f"\nExample API request:")
        print(f'curl -X POST http://localhost:8080/v1/json2video \\')
        print(f'  -H "Content-Type: application/json" \\')
        print(f'  -H "X-API-Key: test-api-key-123" \\')
        print(f'  -d \'{{')
        print(f'    "id": "test_video_001",')
        print(f'    "niche": "{niche}",')
        print(f'    "speech_text": "Your narration text here",')
        print(f'    "clip_count": 3,')
        print(f'    "clip_duration": 10,')
        print(f'    "captions": true,')
        print(f'    "output": "mp4"')
        print(f'  }}\'')
    else:
        print("✗ No videos were added. Please check your Google Drive link.")

if __name__ == "__main__":
    main()