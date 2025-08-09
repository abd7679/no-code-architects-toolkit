#!/usr/bin/env python3
"""
Load environment variables from .env.json2video file
"""

import os
from pathlib import Path
import logging

def load_env_file():
    """Load environment variables from .env.json2video file"""
    env_file = Path('.env.json2video')
    
    if not env_file.exists():
        print(f"Warning: {env_file} not found")
        return
    
    print(f"Loading environment variables from {env_file}")
    
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            
            # Skip comments and empty lines
            if not line or line.startswith('#'):
                continue
            
            # Parse key=value pairs
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                # Remove quotes if present
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                elif value.startswith("'") and value.endswith("'"):
                    value = value[1:-1]
                
                # Set environment variable
                os.environ[key] = value
                print(f"Set {key}={value[:10]}..." if len(value) > 10 else f"Set {key}={value}")
    
    # Add FFmpeg to PATH for Whisper compatibility
    setup_ffmpeg_path()

def setup_ffmpeg_path():
    """Add FFmpeg to PATH so Whisper can find it"""
    try:
        # Get the project root directory
        current_dir = Path(__file__).parent
        ffmpeg_bin_path = current_dir / "ffmpeg-7.1.1-essentials_build" / "bin"
        
        if ffmpeg_bin_path.exists():
            current_path = os.environ.get('PATH', '')
            ffmpeg_path_str = str(ffmpeg_bin_path)
            
            # Only add if not already in PATH
            if ffmpeg_path_str not in current_path:
                os.environ['PATH'] = ffmpeg_path_str + os.pathsep + current_path
                print(f"Added FFmpeg to PATH: {ffmpeg_path_str}")
            else:
                print(f"FFmpeg already in PATH: {ffmpeg_path_str}")
        else:
            print(f"Warning: FFmpeg not found at {ffmpeg_bin_path}")
    except Exception as e:
        print(f"Warning: Failed to setup FFmpeg PATH: {e}")

if __name__ == '__main__':
    load_env_file()