#!/usr/bin/env python3
"""
JSON2Video Setup Script

This script helps you set up the JSON2Video system by:
1. Creating the necessary directory structure
2. Validating environment variables
3. Testing the video library
4. Testing the TTS integration
5. Running a complete end-to-end test
"""

import os
import sys
import json
import logging
from pathlib import Path

def setup_logging():
    """Configure logging for the setup process"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('json2video_setup.log')
        ]
    )

def check_environment():
    """Check if all required environment variables are set"""
    logger = logging.getLogger(__name__)
    logger.info("Checking environment variables...")
    
    required_vars = {
        'API_KEY': 'API authentication key',
        'LOCAL_STORAGE_PATH': 'Local storage directory path',
        'REPLICATE_API_TOKEN': 'Replicate API token for Kokoro TTS'
    }
    
    optional_vars = {
        'GCP_SA_CREDENTIALS': 'Google Cloud service account credentials',
        'GDRIVE_USER': 'Google Drive user email',
        'GCP_BUCKET_NAME': 'Google Cloud Storage bucket name',
        'S3_ENDPOINT_URL': 'S3 compatible storage endpoint',
        'S3_ACCESS_KEY': 'S3 access key',
        'S3_SECRET_KEY': 'S3 secret key',
        'S3_BUCKET_NAME': 'S3 bucket name',
        'S3_REGION': 'S3 region'
    }
    
    missing_required = []
    for var, description in required_vars.items():
        if not os.getenv(var):
            missing_required.append(f"{var} ({description})")
            logger.error(f"Missing required environment variable: {var}")
        else:
            logger.info(f"✓ {var} is set")
    
    for var, description in optional_vars.items():
        if os.getenv(var):
            logger.info(f"✓ {var} is set (optional)")
        else:
            logger.info(f"○ {var} not set (optional: {description})")
    
    if missing_required:
        logger.error("Missing required environment variables:")
        for var in missing_required:
            logger.error(f"  - {var}")
        logger.error("Please set these variables and run the setup again.")
        return False
    
    logger.info("All required environment variables are set!")
    return True

def create_directory_structure():
    """Create the necessary directory structure"""
    logger = logging.getLogger(__name__)
    logger.info("Creating directory structure...")
    
    base_path = Path(os.getenv('LOCAL_STORAGE_PATH', 'C:\\tmp'))
    
    directories = [
        base_path,
        base_path / 'json2video_outputs',
        base_path / 'video_library',
        base_path / 'video_library' / 'tech',
        base_path / 'video_library' / 'lifestyle',
        base_path / 'video_library' / 'education',
        base_path / 'video_library' / 'entertainment',
        base_path / 'temp'
    ]
    
    for directory in directories:
        try:
            directory.mkdir(parents=True, exist_ok=True)
            logger.info(f"✓ Created directory: {directory}")
        except Exception as e:
            logger.error(f"Failed to create directory {directory}: {e}")
            return False
    
    # Create a README file in the video library
    readme_path = base_path / 'video_library' / 'README.md'
    readme_content = """# Video Library Structure

This directory contains your video library organized by niches.

## Directory Structure
```
video_library/
├── tech/           # Technology-related videos
├── lifestyle/      # Lifestyle and wellness videos
├── education/      # Educational content
└── entertainment/  # Entertainment videos
```

## Adding Videos

1. Place your video files (.mp4, .avi, .mov, .mkv, .webm, .m4v) in the appropriate niche folders
2. Videos can be in subdirectories within each niche
3. The system will randomly select videos from the specified niche

## Example
```
tech/
├── ai_demos/
│   ├── demo1.mp4
│   └── demo2.mp4
└── coding_tutorials/
    ├── python_basics.mp4
    └── web_development.mp4
```

## Testing

To test your library setup, add at least one video file to the 'tech' folder and run:
```bash
python test_json2video.py
```
"""
    
    try:
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        logger.info(f"✓ Created README: {readme_path}")
    except Exception as e:
        logger.error(f"Failed to create README: {e}")
    
    logger.info("Directory structure created successfully!")
    return True

def test_video_library():
    """Test the video library setup"""
    logger = logging.getLogger(__name__)
    logger.info("Testing video library...")
    
    try:
        from services.v1.json2video.library_manager import LibraryManager
        
        library_path = os.path.join(os.getenv('LOCAL_STORAGE_PATH', 'C:\\tmp'), 'video_library')
        manager = LibraryManager(library_path)
        
        # Validate library structure
        report = manager.validate_library_structure()
        logger.info(f"Library validation: {json.dumps(report, indent=2)}")
        
        # List available niches
        niches = manager.list_niches()
        logger.info(f"Available niches: {niches}")
        
        if not niches:
            logger.warning("No niches found in the video library")
            return False
        
        # Test each niche
        for niche in niches:
            try:
                info = manager.get_niche_info(niche)
                logger.info(f"Niche '{niche}': {info['video_count']} videos, {info['total_size_mb']:.2f} MB")
                
                if info['video_count'] > 0:
                    # Try to get random clips
                    clips = manager.get_random_clips(niche, count=1)
                    if clips:
                        logger.info(f"✓ Successfully retrieved sample clip from '{niche}': {clips[0]}")
                    else:
                        logger.warning(f"No clips retrieved from '{niche}'")
                else:
                    logger.warning(f"No videos found in niche '{niche}'")
                    
            except Exception as e:
                logger.error(f"Error testing niche '{niche}': {e}")
        
        logger.info("Video library test completed!")
        return True
        
    except Exception as e:
        logger.error(f"Error testing video library: {e}")
        return False

def test_tts_integration():
    """Test the TTS integration"""
    logger = logging.getLogger(__name__)
    logger.info("Testing TTS integration...")
    
    try:
        from services.v1.json2video.speech_generator import SpeechGenerator
        
        generator = SpeechGenerator()
        temp_dir = os.path.join(os.getenv('LOCAL_STORAGE_PATH', 'C:\\tmp'), 'temp')
        
        test_text = "This is a test of the text-to-speech system for JSON2Video."
        
        logger.info("Generating test speech...")
        audio_path = generator.generate_speech(test_text, temp_dir, voice='default')
        
        if os.path.exists(audio_path):
            file_size = os.path.getsize(audio_path)
            logger.info(f"✓ TTS test successful! Generated audio: {audio_path} ({file_size} bytes)")
            
            # Clean up test file
            try:
                os.remove(audio_path)
                logger.info("Cleaned up test audio file")
            except:
                pass
            
            return True
        else:
            logger.error("TTS test failed - no audio file generated")
            return False
            
    except Exception as e:
        logger.error(f"Error testing TTS integration: {e}")
        return False

def run_end_to_end_test():
    """Run a complete end-to-end test"""
    logger = logging.getLogger(__name__)
    logger.info("Running end-to-end test...")
    
    try:
        import requests
        import time
        
        # Check if server is running
        try:
            response = requests.get('http://localhost:8080/health', timeout=5)
            if response.status_code != 200:
                logger.error("Server is not running or not healthy. Please start the server first.")
                return False
        except requests.exceptions.RequestException:
            logger.error("Cannot connect to server at http://localhost:8080. Please start the server first.")
            return False
        
        # Prepare test payload
        library_path = os.path.join(os.getenv('LOCAL_STORAGE_PATH', 'C:\\tmp'), 'video_library')
        
        payload = {
            "id": "setup_test_001",
            "niche": "tech",
            "speech_text": "This is an end-to-end test of the JSON2Video system. The system combines random video clips with AI-generated speech to create engaging content.",
            "clip_count": 2,
            "clip_duration": 3,
            "library_path": library_path,
            "captions": True,
            "output": "mp4"
        }
        
        headers = {
            "Content-Type": "application/json",
            "X-API-Key": os.getenv('API_KEY')
        }
        
        logger.info("Sending test request to /v1/json2video...")
        response = requests.post(
            "http://localhost:8080/v1/json2video",
            json=payload,
            headers=headers,
            timeout=300
        )
        
        logger.info(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"✓ End-to-end test successful! Response: {json.dumps(result, indent=2)}")
            
            if 'video_path' in result and os.path.exists(result['video_path']):
                file_size = os.path.getsize(result['video_path'])
                logger.info(f"Generated video file: {result['video_path']} ({file_size} bytes)")
            
            return True
        elif response.status_code == 202:
            logger.info("Request queued successfully (async processing)")
            return True
        else:
            logger.error(f"End-to-end test failed: {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"Error in end-to-end test: {e}")
        return False

def main():
    """Main setup function"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("=== JSON2Video Setup Script ===")
    logger.info("This script will help you set up and test the JSON2Video system.")
    
    # Step 1: Check environment
    if not check_environment():
        logger.error("Environment check failed. Please fix the issues and run again.")
        return False
    
    # Step 2: Create directory structure
    if not create_directory_structure():
        logger.error("Failed to create directory structure.")
        return False
    
    # Step 3: Test video library
    if not test_video_library():
        logger.warning("Video library test had issues. You may need to add video files.")
    
    # Step 4: Test TTS integration
    if not test_tts_integration():
        logger.error("TTS integration test failed.")
        return False
    
    # Step 5: Run end-to-end test (optional)
    logger.info("\n=== Optional: End-to-End Test ===")
    logger.info("To run the end-to-end test, make sure:")
    logger.info("1. The server is running (python app.py)")
    logger.info("2. You have at least one video file in the 'tech' folder")
    
    user_input = input("\nWould you like to run the end-to-end test now? (y/n): ")
    if user_input.lower() in ['y', 'yes']:
        if not run_end_to_end_test():
            logger.warning("End-to-end test failed. Check the logs for details.")
    
    logger.info("\n=== Setup Complete! ===")
    logger.info("Your JSON2Video system is ready to use.")
    logger.info("\nNext steps:")
    logger.info("1. Add video files to your library folders")
    logger.info("2. Start the server: python app.py")
    logger.info("3. Test the API: python test_json2video.py")
    logger.info("4. Check the documentation for API usage")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)