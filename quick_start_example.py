#!/usr/bin/env python3
"""
Quick Start Example for NCA Toolkit

This script demonstrates how to generate a video with custom captions.
Simply modify the configuration below and run this script.
"""

import sys
import os

# Add toolkit to Python path
toolkit_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, toolkit_path)

# Load environment variables
from load_env import load_env_file
load_env_file()

# Import the video generation service
from services.v1.json2video.json2video_service import Json2VideoService

def main():
    print("🎬 NCA Toolkit - Quick Start Example")
    print("=" * 40)
    
    # ========================================
    # CUSTOMIZE YOUR VIDEO CONFIGURATION HERE
    # ========================================
    
    config = {
        # Basic Settings
        "id": "my_first_video",
        "niche": "tech",  # ← Change to your video folder name (e.g., "tech", "fitness", "travel")
        "speech_text": "Welcome to our amazing cooking tutorial! Today we'll create something delicious together.",  # ← Your script/narration
        "library_path": "c:/Users/LENOVO/Downloads/revideo/no-code-architects-toolkit/video_library",  # ← Path to your video library
        "clip_count": 3,  # ← Number of video clips to use
        
        # Caption Settings (NEW: Now fully customizable!)
        "captions": {
            "enabled": True,
            "font_size": 56,  # ← 32=Small, 48=Medium, 64=Large, 80=XL
            "style": "karaoke",  # ← "classic", "word_by_word", "karaoke", "highlight"
      
            "position": "bottom_center",  # ← "top_center", "middle_center", "bottom_center", etc.
            "line_color": "#FFFFFF",  # ← Text color (white)
            "outline_color": "#000000",  # ← Outline color (black)
            "outline_width": 2,  # ← Outline thickness
            "font_family": "Arial"  # ← Font family
        },
        
        # Voice Settings (optional)
        "voice_settings": {
            "voice": "default"
        },
        
        # Output Settings (optional)
        "output": {
            "format": "mp4",
            "resolution": "1080x1920"  # ← Vertical video for social media
        }
    }
    
    # ========================================
    # GENERATE THE VIDEO
    # ========================================
    
    print(f"📁 Niche: {config['niche']}")
    print(f"📝 Script: {config['speech_text'][:50]}...")
    print(f"🎨 Caption Size: {config['captions']['font_size']}")
    print(f"📍 Caption Position: {config['captions']['position']}")
    print("\n🚀 Starting video generation...")
    
    try:
        # Generate the video
        result = Json2VideoService.generate_video(config)
        
        # Check results
        if result.get('success'):
            print("\n✅ SUCCESS! Video generated successfully!")
            print(f"📹 Video Path: {result.get('video_path')}")
            print(f"⏱️  Duration: {result.get('duration', 'Unknown')} seconds")
            print(f"📊 Video Info: {result.get('video_info', {})}")
            
            # Show output location
            output_dir = os.path.dirname(result.get('video_path', ''))
            print(f"\n📂 Check your video in: {output_dir}")
            
        else:
            print("\n❌ ERROR: Video generation failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
            print(f"Details: {result.get('details', 'No details available')}")
            
    except Exception as e:
        print(f"\n💥 EXCEPTION: {str(e)}")
        print("\nTroubleshooting tips:")
        print("1. Make sure your video library path exists")
        print("2. Check that your niche folder has .mp4 files")
        print("3. Verify .env.json2video is configured")
        print("4. Run: python test_caption_config.py")

def show_examples():
    """
    Show different configuration examples
    """
    print("\n🎯 CONFIGURATION EXAMPLES:")
    print("=" * 30)
    
    examples = {
        "Large Yellow Captions (Cooking)": {
            "niche": "cooking",
            "captions": {
                "font_size": 64,
                "line_color": "#FFFF00",  # Yellow
                "outline_color": "#000000",  # Black outline
                "outline_width": 3
            }
        },
        
        "Top Captions (Tech Review)": {
            "niche": "tech",
            "captions": {
                "font_size": 52,
                "position": "top_center",
                "style": "highlight"
            }
        },
        
        "Karaoke Style (Fitness)": {
            "niche": "fitness",
            "captions": {
                "font_size": 48,
                "style": "karaoke",
                "line_color": "#00FF00",  # Green
                "word_color": "#FF0000"   # Red highlight
            }
        }
    }
    
    for name, config in examples.items():
        print(f"\n{name}:")
        print(f"  Niche: {config['niche']}")
        for key, value in config['captions'].items():
            print(f"  {key}: {value}")

if __name__ == "__main__":
    # Show examples first
    show_examples()
    
    print("\n" + "=" * 50)
    input("Press Enter to run the example above...")
    
    # Run the main example
    main()
    
    print("\n🎉 Done! Check the HOW_TO_USE_GUIDE.md for more examples.")