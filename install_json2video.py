#!/usr/bin/env python3
"""
JSON2Video Installation and Setup Script

This script helps you install and configure the JSON2Video system.
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def install_dependencies():
    """Install Python dependencies"""
    print("\n=== Installing Dependencies ===")
    
    # Check if pip is available
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], check=True, capture_output=True)
    except subprocess.CalledProcessError:
        print("✗ pip is not available. Please install pip first.")
        return False
    
    # Install requirements
    if not run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing Python packages"):
        return False
    
    # Install additional dependencies that might be missing
    additional_deps = [
        "replicate",
        "ffmpeg-python",
        "google-cloud-storage",
        "boto3",
        "pyttsx3"
    ]
    
    for dep in additional_deps:
        run_command(f"{sys.executable} -m pip install {dep}", f"Installing {dep}")
    
    return True

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    print("\n=== Checking FFmpeg ===")
    
    try:
        result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ FFmpeg is installed")
            return True
    except FileNotFoundError:
        pass
    
    print("✗ FFmpeg is not installed or not in PATH")
    print("Please install FFmpeg:")
    print("  Windows: Download from https://ffmpeg.org/download.html")
    print("  Or use chocolatey: choco install ffmpeg")
    print("  Or use winget: winget install FFmpeg")
    return False

def create_env_file():
    """Create environment configuration file"""
    print("\n=== Creating Environment Configuration ===")
    
    env_file = ".env.json2video"
    
    if os.path.exists(env_file):
        print(f"✓ {env_file} already exists")
        return True
    
    # Get user input for configuration
    print("\nPlease provide the following configuration:")
    
    replicate_token = input("Enter your Replicate API token (or press Enter to skip): ").strip()
    if not replicate_token:
        replicate_token = "your_replicate_api_token_here"
    
    api_key = input("Enter your API key for authentication (default: test-api-key-123): ").strip()
    if not api_key:
        api_key = "test-api-key-123"
    
    library_path = input("Enter video library path (default: ./video_library): ").strip()
    if not library_path:
        library_path = "./video_library"
    
    # Create environment file
    env_content = f"""# JSON2Video Environment Configuration
# Copy this file to .env.json2video and update the values

# API Configuration
API_KEY={api_key}
REPLICATE_API_TOKEN={replicate_token}

# Video Library
VIDEO_LIBRARY_PATH={library_path}

# TTS Configuration
KOKORO_MODEL=jaaari/kokoro-82m
DEFAULT_VOICE=af_sarah
SPEECH_SPEED=1.0
SPEECH_PITCH=0.0

# Video Processing
DEFAULT_RESOLUTION=1080p
DEFAULT_FORMAT=mp4
MAX_CLIP_DURATION=30
MIN_CLIP_DURATION=5

# Storage (Optional - for cloud integration)
# GOOGLE_DRIVE_ENABLED=false
# GOOGLE_DRIVE_FOLDER_ID=your_folder_id
# GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account.json
# AWS_ACCESS_KEY_ID=your_access_key
# AWS_SECRET_ACCESS_KEY=your_secret_key
# S3_BUCKET_NAME=your_bucket_name

# Queue Configuration
QUEUE_ENABLED=true
MAX_QUEUE_SIZE=100
WORKER_THREADS=2

# Logging
LOG_LEVEL=INFO
LOG_FILE=json2video.log
"""
    
    try:
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(env_content)
        print(f"✓ Created {env_file}")
        print(f"Please review and update {env_file} with your actual configuration")
        
        # Set environment variables for current session
        os.environ['API_KEY'] = api_key
        os.environ['REPLICATE_API_TOKEN'] = replicate_token
        os.environ['VIDEO_LIBRARY_PATH'] = library_path
        
        return True
    except Exception as e:
        print(f"✗ Failed to create {env_file}: {e}")
        return False

def create_directory_structure():
    """Create necessary directories"""
    print("\n=== Creating Directory Structure ===")
    
    directories = [
        "video_library",
        "video_library/tech",
        "video_library/lifestyle",
        "video_library/education",
        "tmp",
        "logs"
    ]
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"✓ Created directory: {directory}")
        except Exception as e:
            print(f"✗ Failed to create directory {directory}: {e}")
    
    # Create README for video library
    readme_content = """# Video Library

This directory contains video clips organized by niche/category.

## Structure
```
video_library/
├── tech/           # Technology-related videos
├── lifestyle/      # Lifestyle and general content
├── education/      # Educational content
└── [other niches]/ # Add more categories as needed
```

## Adding Videos

1. Create a folder for your niche (e.g., 'cooking', 'travel', 'fitness')
2. Add MP4 video files to the folder
3. Videos should be:
   - MP4 format
   - Good quality (720p or higher recommended)
   - 5-60 seconds duration
   - Appropriate for background content

## Supported Formats
- MP4 (recommended)
- AVI
- MOV
- MKV

## Tips
- Use descriptive filenames
- Keep videos under 100MB for better performance
- Ensure videos are royalty-free or you have proper licensing
"""
    
    try:
        with open("video_library/README.md", 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print("✓ Created video library README")
    except Exception as e:
        print(f"✗ Failed to create README: {e}")

def run_tests():
    """Run basic tests to verify installation"""
    print("\n=== Running Tests ===")
    
    # Test imports
    try:
        from services.v1.json2video.library_manager import LibraryManager
        from services.v1.json2video.speech_generator import SpeechGenerator
        from services.v1.json2video.json2video_service import JSON2VideoService
        print("✓ All imports successful")
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False
    
    # Test library manager
    try:
        library = LibraryManager("./video_library")
        niches = library.get_available_niches()
        print(f"✓ Library manager working. Available niches: {niches}")
    except Exception as e:
        print(f"✗ Library manager error: {e}")
    
    # Test speech generator (basic initialization)
    try:
        generator = SpeechGenerator()
        print("✓ Speech generator initialized")
    except Exception as e:
        print(f"✗ Speech generator error: {e}")
    
    return True

def main():
    """Main installation process"""
    print("JSON2Video Installation and Setup")
    print("=" * 40)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("✗ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✓ Python {sys.version.split()[0]} detected")
    
    # Installation steps
    steps = [
        (install_dependencies, "Installing dependencies"),
        (check_ffmpeg, "Checking FFmpeg"),
        (create_env_file, "Creating environment configuration"),
        (create_directory_structure, "Creating directory structure"),
        (run_tests, "Running basic tests")
    ]
    
    failed_steps = []
    
    for step_func, step_name in steps:
        try:
            if not step_func():
                failed_steps.append(step_name)
        except Exception as e:
            print(f"✗ {step_name} failed with exception: {e}")
            failed_steps.append(step_name)
    
    # Summary
    print("\n" + "=" * 40)
    print("Installation Summary")
    print("=" * 40)
    
    if not failed_steps:
        print("✓ Installation completed successfully!")
        print("\nNext steps:")
        print("1. Review and update .env.json2video with your configuration")
        print("2. Add video files to the video_library directories")
        print("3. Start the server: python app.py")
        print("4. Test the API: python test_json2video.py")
    else:
        print(f"✗ Installation completed with {len(failed_steps)} issues:")
        for step in failed_steps:
            print(f"  - {step}")
        print("\nPlease resolve these issues before using the system.")
    
    print("\nFor more information, see README.md")

if __name__ == "__main__":
    main()