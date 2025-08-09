#!/usr/bin/env python3
"""
Video Library Setup Utility

This script helps you set up your video library from:
1. Google Drive public links
2. ZIP files (local or remote)
3. Local directories
"""

import os
import sys
import requests
import zipfile
import shutil
from pathlib import Path
from urllib.parse import urlparse
import tempfile

def extract_google_drive_id(url):
    """Extract file ID from Google Drive URL"""
    if 'drive.google.com' in url:
        if '/file/d/' in url:
            return url.split('/file/d/')[1].split('/')[0]
        elif 'id=' in url:
            return url.split('id=')[1].split('&')[0]
    return None

def download_from_google_drive(file_id, destination):
    """Download file from Google Drive using file ID"""
    print(f"Downloading from Google Drive (ID: {file_id})...")
    
    # Google Drive direct download URL
    url = f"https://drive.google.com/uc?export=download&id={file_id}"
    
    session = requests.Session()
    response = session.get(url, stream=True)
    
    # Handle large files that require confirmation
    if 'download_warning' in response.cookies:
        params = {'id': file_id, 'confirm': response.cookies['download_warning']}
        response = session.get(url, params=params, stream=True)
    
    if response.status_code == 200:
        with open(destination, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        print(f"✓ Downloaded to: {destination}")
        return True
    else:
        print(f"✗ Download failed: HTTP {response.status_code}")
        return False

def download_from_url(url, destination):
    """Download file from any URL"""
    print(f"Downloading from: {url}")
    
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(destination, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        print(f"✓ Downloaded to: {destination}")
        return True
    except Exception as e:
        print(f"✗ Download failed: {e}")
        return False

def extract_zip(zip_path, extract_to):
    """Extract ZIP file to destination"""
    print(f"Extracting ZIP file: {zip_path}")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"✓ Extracted to: {extract_to}")
        return True
    except Exception as e:
        print(f"✗ Extraction failed: {e}")
        return False

def organize_videos(source_dir, library_path, niche=None):
    """Organize video files into library structure"""
    print(f"Organizing videos from: {source_dir}")
    
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm'}
    organized_count = 0
    
    # Create library directory if it doesn't exist
    os.makedirs(library_path, exist_ok=True)
    
    # If no niche specified, try to detect from folder structure or ask user
    if not niche:
        niche = detect_or_ask_niche(source_dir)
    
    niche_path = os.path.join(library_path, niche)
    os.makedirs(niche_path, exist_ok=True)
    
    # Walk through source directory and find video files
    for root, dirs, files in os.walk(source_dir):
        for file in files:
            file_path = os.path.join(root, file)
            file_ext = os.path.splitext(file)[1].lower()
            
            if file_ext in video_extensions:
                # Create a clean filename
                clean_name = clean_filename(file)
                dest_path = os.path.join(niche_path, clean_name)
                
                # Avoid overwriting existing files
                counter = 1
                base_name, ext = os.path.splitext(clean_name)
                while os.path.exists(dest_path):
                    dest_path = os.path.join(niche_path, f"{base_name}_{counter}{ext}")
                    counter += 1
                
                try:
                    shutil.copy2(file_path, dest_path)
                    print(f"✓ Copied: {file} -> {niche}/{os.path.basename(dest_path)}")
                    organized_count += 1
                except Exception as e:
                    print(f"✗ Failed to copy {file}: {e}")
    
    print(f"\n✓ Organized {organized_count} video files into '{niche}' niche")
    return organized_count

def detect_or_ask_niche(source_dir):
    """Detect niche from directory name or ask user"""
    dir_name = os.path.basename(source_dir).lower()
    
    # Common niche mappings
    niche_keywords = {
        'tech': ['tech', 'technology', 'coding', 'programming', 'software'],
        'lifestyle': ['lifestyle', 'life', 'daily', 'vlog', 'personal'],
        'education': ['education', 'learning', 'tutorial', 'course', 'lesson'],
        'business': ['business', 'entrepreneur', 'startup', 'corporate'],
        'fitness': ['fitness', 'workout', 'gym', 'exercise', 'health'],
        'cooking': ['cooking', 'recipe', 'food', 'kitchen', 'chef'],
        'travel': ['travel', 'vacation', 'trip', 'adventure', 'explore'],
        'gaming': ['gaming', 'game', 'esports', 'gameplay']
    }
    
    # Try to detect from directory name
    for niche, keywords in niche_keywords.items():
        if any(keyword in dir_name for keyword in keywords):
            print(f"Detected niche: {niche}")
            return niche
    
    # Ask user to specify
    print(f"\nCouldn't auto-detect niche from directory name: {dir_name}")
    print("Available niches:")
    available_niches = list(niche_keywords.keys()) + ['other']
    for i, niche in enumerate(available_niches, 1):
        print(f"  {i}. {niche}")
    
    while True:
        try:
            choice = input("\nSelect niche (number or name): ").strip().lower()
            
            # Try as number
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(available_niches):
                    return available_niches[idx]
            
            # Try as name
            if choice in available_niches:
                return choice
            
            # Custom niche
            if choice == 'other' or choice not in available_niches:
                custom = input("Enter custom niche name: ").strip().lower()
                if custom:
                    return custom
            
            print("Invalid choice. Please try again.")
        except KeyboardInterrupt:
            print("\nCancelled.")
            sys.exit(1)

def clean_filename(filename):
    """Clean filename for better organization"""
    # Remove special characters and normalize
    import re
    name, ext = os.path.splitext(filename)
    clean_name = re.sub(r'[^a-zA-Z0-9_\-\s]', '', name)
    clean_name = re.sub(r'\s+', '_', clean_name.strip())
    return f"{clean_name}{ext}"

def setup_from_google_drive(drive_url, library_path):
    """Setup library from Google Drive link"""
    print("=== Setting up from Google Drive ===")
    
    file_id = extract_google_drive_id(drive_url)
    if not file_id:
        print("✗ Invalid Google Drive URL. Please provide a valid public link.")
        return False
    
    # Create temporary directory for download
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_file = os.path.join(temp_dir, "download.zip")
        
        # Download from Google Drive
        if not download_from_google_drive(file_id, temp_file):
            return False
        
        # Check if it's a ZIP file
        if zipfile.is_zipfile(temp_file):
            extract_dir = os.path.join(temp_dir, "extracted")
            if extract_zip(temp_file, extract_dir):
                return organize_videos(extract_dir, library_path) > 0
        else:
            print("Downloaded file is not a ZIP. Treating as single video file.")
            # Handle single video file
            return organize_videos(temp_dir, library_path) > 0
    
    return False

def setup_from_zip(zip_path, library_path):
    """Setup library from ZIP file"""
    print(f"=== Setting up from ZIP file: {zip_path} ===")
    
    if not os.path.exists(zip_path):
        print(f"✗ ZIP file not found: {zip_path}")
        return False
    
    with tempfile.TemporaryDirectory() as temp_dir:
        if extract_zip(zip_path, temp_dir):
            return organize_videos(temp_dir, library_path) > 0
    
    return False

def setup_from_directory(source_dir, library_path):
    """Setup library from local directory"""
    print(f"=== Setting up from directory: {source_dir} ===")
    
    if not os.path.exists(source_dir):
        print(f"✗ Directory not found: {source_dir}")
        return False
    
    return organize_videos(source_dir, library_path) > 0

def main():
    """Main setup process"""
    print("Video Library Setup Utility")
    print("=" * 40)
    
    # Get library path
    default_library = "./video_library"
    library_path = input(f"Enter video library path (default: {default_library}): ").strip()
    if not library_path:
        library_path = default_library
    
    library_path = os.path.abspath(library_path)
    print(f"Using library path: {library_path}")
    
    # Get source
    print("\nChoose source type:")
    print("1. Google Drive public link")
    print("2. Local ZIP file")
    print("3. Remote ZIP file (URL)")
    print("4. Local directory")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    success = False
    
    if choice == '1':
        drive_url = input("Enter Google Drive public link: ").strip()
        if drive_url:
            success = setup_from_google_drive(drive_url, library_path)
    
    elif choice == '2':
        zip_path = input("Enter path to ZIP file: ").strip()
        if zip_path:
            success = setup_from_zip(zip_path, library_path)
    
    elif choice == '3':
        zip_url = input("Enter ZIP file URL: ").strip()
        if zip_url:
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_zip = os.path.join(temp_dir, "download.zip")
                if download_from_url(zip_url, temp_zip):
                    success = setup_from_zip(temp_zip, library_path)
    
    elif choice == '4':
        source_dir = input("Enter source directory path: ").strip()
        if source_dir:
            success = setup_from_directory(source_dir, library_path)
    
    else:
        print("Invalid choice.")
        return
    
    # Summary
    print("\n" + "=" * 40)
    if success:
        print("✓ Video library setup completed successfully!")
        print(f"\nLibrary location: {library_path}")
        print("\nNext steps:")
        print("1. Start the server: python app.py")
        print("2. Test the API: python test_json2video.py")
        print("3. Check available niches in your library")
    else:
        print("✗ Setup failed. Please check the errors above.")

if __name__ == "__main__":
    main()