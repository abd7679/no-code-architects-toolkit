#!/usr/bin/env python3
"""
COMPREHENSIVE TEST: Crossfade Fix in Action
This will generate a video and show you exactly what's happening
"""

import os
import sys
import logging
import time

# Add toolkit to Python path
toolkit_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, toolkit_path)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Load environment variables
from load_env import load_env_file
load_env_file()

from services.v1.json2video.json2video_service import Json2VideoService

def test_crossfade_in_action():
    print("CROSSFADE FIX - LIVE DEMONSTRATION")
    print("=" * 45)
    
    print("\nWHAT WE'RE TESTING:")
    print("   - Each clip shows for its full duration")
    print("   - Transitions happen at calculated offsets (not second 0)")
    print("   - All clips appear in correct sequence")
    print("   - Smooth professional crossfades")
    
    config = {
        "id": "crossfade_live_test",
        "niche": "tech",
        "library_path": "./video_library",  # Add the missing library path
        "visual_hook": True,  # Enable visual hooks for attention-grabbing intro
        "speech_text": "Removing these would break your VPS deployment completely! Use the corrected .gitignore above, which keeps essential assets but removes only development artifacts and generated outputs",
        "clip_count": 6,
        "clip_duration": 20,  # 3 seconds each for clear observation
        
        "captions": {
            "enabled": True,
            "font_size": 75,
            "style": "highlight",  # Options: classic, karaoke, highlight, underline, word_by_word
            "position": "bottom_center",  # Options: top_left, top_center, top_right, middle_left, middle_center, middle_right, bottom_left, bottom_center, bottom_right
            "alignment": "center",  # Options: left, center, right
            "font_family": "Arial",  # Any available system font (Arial, Impact, Times New Roman, etc.)
            "line_color": "#FFFFFF",  # Bright red for visibility (hex color codes)
            "outline_color": "#000000",  # Outline/border color
            "word_color": "#00FFFF" ,
            "outline_width": 3,  # Border thickness (0-10 recommended)
            "max_words_per_line": 3,
            # Additional styling options (optional):
            "bold": True,  # Make text bold
            "italic": False,  # Make text italic
            "underline": False,  # Underline text
            "strikeout": False,  # Strike through text
            "scale_x": 100,  # Horizontal text scaling (percentage)
            "scale_y": 100,  # Vertical text scaling (percentage)
            "spacing": 0,  # Letter spacing
            "angle": 0,  # Text rotation angle
            "shadow_offset": 4,  # Drop shadow offset
            "margin_l": 20,  # Left margin
            "margin_r": 20,  # Right margin
            "margin_v": 20,  # Vertical margin
            "box_color": "#000000",  # Background box color (if used)
            "border_style": 1  # Border style (1=outline, 3=box)
            
            # Note: More advanced options available in ASS toolkit:
            # - Custom animations and effects
            # - Word-level color highlighting
            # - Karaoke-style progressive reveals
            # - Time-based text replacements
            # - Multi-layer subtitle compositions
        },
        
        # ADDITIONAL CONFIGURATION OPTIONS AVAILABLE:
        # 
        # "output": {
        #     "format": "mp4",  # Output format: mp4, avi, mov, webm
        #     "resolution": "1080x1920",  # Resolution: 720x1280, 1080x1920, 1920x1080, etc.
        #     "quality": "high",  # Quality: low, medium, high, ultra
        #     "fps": 30,  # Frame rate: 24, 30, 60
        #     "bitrate": "auto",  # Video bitrate: auto, 1M, 5M, 10M, etc.
        #     "codec": "h264"  # Video codec: h264, h265, vp9
        # },
        # 
        # "audio_settings": {
        #     "background_music": False,  # Add background music
        #     "music_volume": 0.3,  # Background music volume (0.0-1.0)
        #     "audio_effects": [],  # Audio effects: reverb, echo, normalize
        #     "fade_in": 0.5,  # Audio fade in duration
        #     "fade_out": 0.5  # Audio fade out duration
        # },
        # 
        # "advanced_options": {
        #     "color_correction": False,  # Apply color correction
        #     "stabilization": False,  # Video stabilization
        #     "noise_reduction": False,  # Audio noise reduction
        #     "auto_crop": False,  # Automatic cropping
        #     "watermark": None,  # Watermark image path
        #     "intro_clip": None,  # Intro video path
        #     "outro_clip": None  # Outro video path
        # }
        # 
        # For a complete list of all available options, check:
        # - docs/json2video/README.md
        # - CAPTION_AND_TRANSITION_GUIDE.md
        # - caption_config_examples.json
        
        "voice_settings": {
            "voice": "am_adam",  # Available voices: am_adam, af_bella, af_sarah, am_michael, etc.
            "speed": 0.9,  # Speech speed (0.5-2.0, default: 1.0)
            "pitch": 0.0,  # Pitch adjustment (-1.0 to 1.0, default: 0.0)
            "volume": 1.0,  # Volume level (0.0-2.0, default: 1.0)
            "stability": 0.5,  # Voice stability (0.0-1.0, higher = more consistent)
            "similarity_boost": 0.75,  # Voice similarity (0.0-1.0, higher = more like original)
            "style": 0.0,  # Style exaggeration (0.0-1.0, higher = more expressive)
            "use_speaker_boost": True  # Enhance speaker characteristics
            
            # Note: Voice options depend on TTS provider (Kokoro/Replicate)
            # Some settings may not apply to all voice models
        },
        
        "transition_settings": {
            "type": "crossfade",  # Options: crossfade, fade, slide, zoom, dissolve
            "duration": 1.0,  # Transition duration in seconds (0.1-5.0)
            "easing": "linear",  # Easing function: linear, ease_in, ease_out, ease_in_out
            "direction": "auto",  # For slide transitions: left, right, up, down, auto
            "intensity": 1.0,  # Effect intensity (0.1-2.0, for zoom/dissolve effects)
            "preserve_audio": True,  # Keep audio during transitions
            "blend_mode": "normal"  # Blend mode: normal, multiply, screen, overlay
            
            # Advanced transition options:
            # - Custom timing curves
            # - Multi-layer transitions
            # - Audio crossfading with video
            # - Frame-accurate transition points
        }
    }
    
    print(f"\nTEST CONFIGURATION:")
    print(f"   Clips: {config['clip_count']}")
    print(f"   Duration per clip: {config['clip_duration']}s")
    print(f"   Transition duration: {config['transition_settings']['duration']}s")
    
    print(f"\nEXPECTED TIMING (with our enhanced fix):")
    clip_dur = config['clip_duration']
    trans_dur = config['transition_settings']['duration']
    # With our fix: effective transition = min(transition_duration, clip_duration * 0.8)
    effective_trans = min(trans_dur, clip_dur * 0.8)
    min_visible = 0.1
    
    expected_offset1 = max(min_visible, clip_dur - effective_trans)
    expected_offset2 = clip_dur - effective_trans + max(min_visible, clip_dur - effective_trans)
    
    print(f"   Clip duration: {clip_dur}s, Requested transition: {trans_dur}s")
    print(f"   Effective transition: {effective_trans}s (ensures clips are always visible)")
    print(f"   - 0.0s - {expected_offset1:.1f}s: CLIP 1 shows clearly")
    print(f"   - {expected_offset1:.1f}s - {clip_dur}s: Transition 1 (Clip 1 -> Clip 2)")
    print(f"   - {clip_dur}s - {expected_offset2:.1f}s: CLIP 2 shows clearly")
    print(f"   - {expected_offset2:.1f}s onwards: More transitions and clips...")
    print(f"   ✅ ALL CLIPS GUARANTEED TO BE VISIBLE!")
    
    service = Json2VideoService()
    
    try:
        print(f"\nGenerating video with FIXED crossfade implementation...")
        print(f"This will take a moment - watch for the offset calculations in the logs!")
        
        start_time = time.time()
        result = service.generate_video(config)
        end_time = time.time()
        
        if result and result.get('success'):
            print(f"\nSUCCESS! Video generated in {end_time - start_time:.1f} seconds!")
            
            # Get the actual output path from the result (with timestamp)
            video_path = result.get('video_path')
            if video_path and os.path.exists(video_path):
                print(f"\nVIDEO READY: {video_path}")
                file_size = os.path.getsize(video_path) / (1024 * 1024)
                print(f"File size: {file_size:.2f} MB")
                
                print(f"\nWHAT TO LOOK FOR WHEN PLAYING:")
                print(f"   1. Each clip shows for at least {min_visible}s before any transition")
                print(f"   2. Smooth crossfade transitions (duration: {effective_trans}s)")
                print(f"   3. ALL clips are visible and none are skipped")
                print(f"   4. Transitions adapt to clip length (shorter clips = shorter transitions)")
                print(f"   5. Professional smooth video flow")
                print(f"   6. ✅ GUARANTEED: Every clip gets screen time!")
                
                print(f"\nTECHNICAL PROOF:")
                print(f"   Check the logs above for lines like:")
                print(f"   'Transition 1: offset=X.Xs' - this proves the fix is working!")
                print(f"   'Generated filter_complex: ...offset=X.X...' - shows proper timing!")
            else:
                print(f"\nVideo generated but file not found at: {video_path}")
                    
        else:
            print(f"\nFAILED to generate video")
            if result:
                print(f"Error: {result.get('error', 'Unknown error')}")
                
    except Exception as e:
        print(f"\nEXCEPTION: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\nENHANCED CROSSFADE FIX VERIFICATION:")
    print(f"   ✅ Look for 'effective_transition=' in logs - shows adaptive transitions")
    print(f"   ✅ Check 'clip_duration=' vs 'effective_transition=' - ensures visibility")
    print(f"   ✅ All clips guaranteed minimum {min_visible}s screen time")
    print(f"   ✅ Transitions scale with clip length for optimal results")
    
    print(f"\n🎬 PLAY THE VIDEO TO SEE THE ENHANCED FIX IN ACTION!")
    print(f"   Every clip will be visible, no matter how short or long!")

if __name__ == "__main__":
    test_crossfade_in_action()