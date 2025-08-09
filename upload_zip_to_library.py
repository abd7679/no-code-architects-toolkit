#!/usr/bin/env python3
"""
Simple ZIP Upload to Video Library
Upload a ZIP file from your computer and automatically organize videos into the library.
"""

import os
import sys
import zipfile
import shutil
from pathlib import Path
import json

def load_config():
    """Load configuration from .env.json2video file"""
    config_file = Path('.env.json2video')
    if config_file.exists():
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get('VIDEO_LIBRARY_PATH', './video_library')
        except Exception as e:
            print(f"Warning: Could not load config: {e}")
    return './video_library'

def get_video_extensions():
    """Get list of supported video file extensions"""
    return {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v'}

def detect_niche_from_path(file_path):
    """Detect niche from file path or name"""
    path_lower = str(file_path).lower()
    
    # Check for niche keywords in path
    niche_keywords = {
        'tech': ['tech', 'technology', 'programming', 'coding', 'software', 'computer'],
        'business': ['business', 'entrepreneur', 'startup', 'finance', 'marketing'],
        'education': ['education', 'learning', 'tutorial', 'course', 'lesson'],
        'fitness': ['fitness', 'workout', 'exercise', 'gym', 'health'],
        'cooking': ['cooking', 'recipe', 'food', 'kitchen', 'chef'],
        'gaming': ['gaming', 'game', 'esports', 'gameplay', 'streamer'],
        'lifestyle': ['lifestyle', 'vlog', 'daily', 'life', 'personal'],
        'travel': ['travel', 'vacation', 'trip', 'adventure', 'destination']
    }
    
    for niche, keywords in niche_keywords.items():
        if any(keyword in path_lower for keyword in keywords):
            return niche
    
    return 'lifestyle'  # Default niche

def organize_videos(source_dir, library_path):
    """Organize videos from source directory into library structure"""
    video_extensions = get_video_extensions()
    organized_count = 0
    
    print(f"\nOrganizing videos from: {source_dir}")
    print(f"Into library: {library_path}")
    
    # Walk through all files in source directory
    for root, dirs, files in os.walk(source_dir):
        for file in files:
            file_path = Path(root) / file
            
            # Check if it's a video file
            if file_path.suffix.lower() in video_extensions:
                # Detect niche
                niche = detect_niche_from_path(file_path)
                
                # Create niche directory if it doesn't exist
                niche_dir = Path(library_path) / niche
                niche_dir.mkdir(parents=True, exist_ok=True)
                
                # Copy video to niche directory
                dest_path = niche_dir / file_path.name
                
                # Handle duplicate names
                counter = 1
                original_dest = dest_path
                while dest_path.exists():
                    stem = original_dest.stem
                    suffix = original_dest.suffix
                    dest_path = niche_dir / f"{stem}_{counter}{suffix}"
                    counter += 1
                
                try:
                    shutil.copy2(file_path, dest_path)
                    print(f"  ✓ {file_path.name} → {niche}/{dest_path.name}")
                    organized_count += 1
                except Exception as e:
                    print(f"  ✗ Failed to copy {file_path.name}: {e}")
    
    return organized_count

def extract_zip(zip_path, extract_to):
    """Extract ZIP file to specified directory"""
    print(f"\nExtracting ZIP file: {zip_path}")
    print(f"To: {extract_to}")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print("✓ ZIP file extracted successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to extract ZIP: {e}")
        return False

def show_library_status(library_path):
    """Show current library status"""
    print(f"\n=== Video Library Status ===")
    print(f"Library path: {library_path}")
    
    if not Path(library_path).exists():
        print("Library directory does not exist yet.")
        return
    
    video_extensions = get_video_extensions()
    total_videos = 0
    
    for niche_dir in Path(library_path).iterdir():
        if niche_dir.is_dir() and not niche_dir.name.startswith('.'):
            video_count = len([f for f in niche_dir.iterdir() 
                             if f.is_file() and f.suffix.lower() in video_extensions])
            print(f"  {niche_dir.name}: {video_count} videos")
            total_videos += video_count
    
    print(f"\nTotal videos: {total_videos}")

def main():
    print("=== Simple ZIP Upload to Video Library ===")
    print("This tool will help you upload a ZIP file and organize videos into your library.\n")
    
    # Load library path from config
    library_path = load_config()
    print(f"Video library path: {library_path}")
    
    # Show current status
    show_library_status(library_path)
    
    # Get ZIP file path from user
    print("\n=== Upload ZIP File ===")
    zip_path = input("Enter the full path to your ZIP file: ").strip().strip('"')
    
    if not zip_path:
        print("No ZIP file specified. Exiting.")
        return
    
    zip_path = Path(zip_path)
    
    if not zip_path.exists():
        print(f"Error: ZIP file not found: {zip_path}")
        return
    
    if not zip_path.suffix.lower() == '.zip':
        print(f"Error: File is not a ZIP file: {zip_path}")
        return
    
    # Create temporary extraction directory
    temp_dir = Path('./temp_extraction')
    temp_dir.mkdir(exist_ok=True)
    
    try:
        # Extract ZIP file
        if extract_zip(zip_path, temp_dir):
            # Organize videos into library
            organized_count = organize_videos(temp_dir, library_path)
            
            print(f"\n=== Upload Complete ===")
            print(f"✓ Successfully organized {organized_count} videos")
            
            # Show updated library status
            show_library_status(library_path)
            
            if organized_count > 0:
                print("\n🎉 Your video library is now ready!")
                print("You can now use the JSON2Video API to create videos.")
            else:
                print("\n⚠️  No video files were found in the ZIP archive.")
                print("Make sure your ZIP contains video files (.mp4, .avi, .mov, etc.)")
        
    finally:
        # Clean up temporary directory
        if temp_dir.exists():
            try:
                shutil.rmtree(temp_dir)
                print(f"\n🧹 Cleaned up temporary files")
            except Exception as e:
                print(f"Warning: Could not clean up temp directory: {e}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)