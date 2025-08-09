#!/usr/bin/env python3
"""
Direct ZIP Processor - No User Input Required
Processes the specific ZIP file and verifies success
"""

import os
import sys
import zipfile
import shutil
from pathlib import Path
import json

# Direct path to your ZIP file
ZIP_FILE_PATH = r"c:\Users\LENOVO\Downloads\FALLS-20250721T155504Z-1-001.zip"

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
    return {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v', '.3gp', '.mpg', '.mpeg'}

def detect_niche_from_path(file_path):
    """Detect niche from file path or name"""
    path_lower = str(file_path).lower()
    
    # Check for niche keywords in path
    niche_keywords = {
        'tech': ['tech', 'technology', 'programming', 'coding', 'software', 'computer', 'ai', 'ml'],
        'business': ['business', 'entrepreneur', 'startup', 'finance', 'marketing', 'sales'],
        'education': ['education', 'learning', 'tutorial', 'course', 'lesson', 'teach'],
        'fitness': ['fitness', 'workout', 'exercise', 'gym', 'health', 'sport'],
        'cooking': ['cooking', 'recipe', 'food', 'kitchen', 'chef', 'baking'],
        'gaming': ['gaming', 'game', 'esports', 'gameplay', 'streamer', 'twitch'],
        'lifestyle': ['lifestyle', 'vlog', 'daily', 'life', 'personal', 'family'],
        'travel': ['travel', 'vacation', 'trip', 'adventure', 'destination', 'explore']
    }
    
    for niche, keywords in niche_keywords.items():
        if any(keyword in path_lower for keyword in keywords):
            return niche
    
    return 'lifestyle'  # Default niche

def organize_videos(source_dir, library_path):
    """Organize videos from source directory into library structure"""
    video_extensions = get_video_extensions()
    organized_count = 0
    organized_files = []
    
    print(f"\nScanning for videos in: {source_dir}")
    
    # Walk through all files in source directory
    for root, dirs, files in os.walk(source_dir):
        for file in files:
            file_path = Path(root) / file
            
            # Check if it's a video file
            if file_path.suffix.lower() in video_extensions:
                print(f"Found video: {file_path.name} ({file_path.stat().st_size} bytes)")
                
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
                    print(f"  ✓ Copied to: {niche}/{dest_path.name}")
                    organized_count += 1
                    organized_files.append((file_path.name, niche, dest_path.name))
                except Exception as e:
                    print(f"  ✗ Failed to copy {file_path.name}: {e}")
    
    return organized_count, organized_files

def extract_zip(zip_path, extract_to):
    """Extract ZIP file to specified directory"""
    print(f"\nExtracting ZIP file: {zip_path}")
    print(f"To: {extract_to}")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            file_list = zip_ref.namelist()
            print(f"ZIP contains {len(file_list)} files:")
            for file in file_list[:10]:  # Show first 10 files
                print(f"  - {file}")
            if len(file_list) > 10:
                print(f"  ... and {len(file_list) - 10} more files")
            
            zip_ref.extractall(extract_to)
        print("✓ ZIP file extracted successfully")
        return True, file_list
    except Exception as e:
        print(f"✗ Failed to extract ZIP: {e}")
        return False, []

def verify_library_status(library_path):
    """Verify and show current library status"""
    print(f"\n=== Video Library Verification ===")
    print(f"Library path: {library_path}")
    
    if not Path(library_path).exists():
        print("❌ Library directory does not exist")
        return 0, {}
    
    video_extensions = get_video_extensions()
    total_videos = 0
    niche_counts = {}
    
    for niche_dir in Path(library_path).iterdir():
        if niche_dir.is_dir() and not niche_dir.name.startswith('.'):
            videos = [f for f in niche_dir.iterdir() 
                     if f.is_file() and f.suffix.lower() in video_extensions]
            video_count = len(videos)
            niche_counts[niche_dir.name] = video_count
            total_videos += video_count
            
            if video_count > 0:
                print(f"  ✅ {niche_dir.name}: {video_count} videos")
                for video in videos[:3]:  # Show first 3 videos
                    print(f"    - {video.name}")
                if len(videos) > 3:
                    print(f"    ... and {len(videos) - 3} more")
            else:
                print(f"  📁 {niche_dir.name}: {video_count} videos")
    
    print(f"\n📊 Total videos in library: {total_videos}")
    return total_videos, niche_counts

def main():
    print("=== Direct ZIP Processor ===")
    print(f"Processing ZIP file: {ZIP_FILE_PATH}")
    
    # Check if ZIP file exists
    zip_path = Path(ZIP_FILE_PATH)
    if not zip_path.exists():
        print(f"❌ ERROR: ZIP file not found at: {ZIP_FILE_PATH}")
        print("Please check the file path and try again.")
        return False
    
    print(f"✅ ZIP file found: {zip_path.name} ({zip_path.stat().st_size:,} bytes)")
    
    # Load library path from config
    library_path = load_config()
    print(f"📁 Video library path: {library_path}")
    
    # Show initial library status
    print("\n=== Before Processing ===")
    initial_count, initial_niches = verify_library_status(library_path)
    
    # Create temporary extraction directory
    temp_dir = Path('./temp_extraction_direct')
    if temp_dir.exists():
        shutil.rmtree(temp_dir)
    temp_dir.mkdir(exist_ok=True)
    
    success = False
    try:
        # Extract ZIP file
        extracted, file_list = extract_zip(zip_path, temp_dir)
        if extracted:
            # Organize videos into library
            organized_count, organized_files = organize_videos(temp_dir, library_path)
            
            print(f"\n=== Processing Results ===")
            print(f"📦 Files in ZIP: {len(file_list)}")
            print(f"🎬 Videos organized: {organized_count}")
            
            if organized_files:
                print("\n📋 Organized videos:")
                for original, niche, final in organized_files:
                    print(f"  {original} → {niche}/{final}")
            
            # Show final library status
            print("\n=== After Processing ===")
            final_count, final_niches = verify_library_status(library_path)
            
            added_videos = final_count - initial_count
            print(f"\n🎉 SUCCESS: Added {added_videos} videos to library!")
            
            if added_videos > 0:
                print("\n✅ Your video library is now ready for JSON2Video!")
                success = True
            else:
                print("\n⚠️  No video files were found or added.")
                print("Check that your ZIP contains video files with supported extensions.")
        
    except Exception as e:
        print(f"\n❌ ERROR during processing: {e}")
        
    finally:
        # Clean up temporary directory
        if temp_dir.exists():
            try:
                shutil.rmtree(temp_dir)
                print(f"\n🧹 Cleaned up temporary files")
            except Exception as e:
                print(f"Warning: Could not clean up temp directory: {e}")
    
    return success

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🎊 All done! Your videos are ready to use.")
        else:
            print("\n❌ Processing failed. Check the errors above.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)