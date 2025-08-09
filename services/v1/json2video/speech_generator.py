# Copyright (c) 2025 Stephen G. Pope

import os
import logging
import requests
import tempfile
import uuid
import replicate
from typing import Optional, Dict, Any
from pathlib import Path

class SpeechGenerator:
    """
    Handles text-to-speech generation using Kokoro API or fallback TTS
    """
    
    def __init__(self):
        # Get Replicate API token from environment or use the correct one
        self.replicate_api_token = os.getenv('REPLICATE_API_TOKEN')
        self.kokoro_model = 'jaaari/kokoro-82m'
        self.last_duration = 0
        
        # Set up Replicate client
        os.environ['REPLICATE_API_TOKEN'] = self.replicate_api_token
        logging.info(f"Using Replicate API token: {self.replicate_api_token[:10]}...")
        
    def generate_speech(self, text: str, output_dir: str, voice: str = 'default') -> str:
        """
        Generate speech from text
        
        Args:
            text: Text to convert to speech
            output_dir: Directory to save the audio file
            voice: Voice to use for speech generation
            
        Returns:
            Path to the generated audio file
        """
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate unique filename
        audio_filename = f"speech_{uuid.uuid4().hex[:8]}.wav"  # Use WAV as Kokoro outputs WAV
        audio_path = os.path.join(output_dir, audio_filename)
        
        # Only use Replicate Kokoro API - no fallbacks
        if not self.replicate_api_token:
            raise Exception("REPLICATE_API_TOKEN is required for speech generation")
        
        try:
            self._generate_with_replicate_kokoro(text, audio_path, voice)
            logging.info(f"Generated speech with Replicate Kokoro API: {audio_path}")
            return audio_path
        except Exception as e:
            logging.error(f"Speech generation failed: {str(e)}")
            raise Exception(f"Speech generation failed: {str(e)}")  # Fail fast, no fallbacks
    
    def _generate_with_replicate_kokoro(self, text: str, output_path: str, voice: str) -> bool:
        """
        Generate speech using Replicate Kokoro API
        
        Args:
            text: Text to convert
            output_path: Path to save audio file
            voice: Voice to use (maps to Kokoro voice names)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Map generic voice names to Kokoro voice names
            voice_mapping = {
                'default': 'af_bella',
                'female': 'af_bella',
                'male': 'am_michael',
                'british_female': 'bf_emma',
                'british_male': 'bm_lewis',
                'am_adam': 'am_adam',
                'am_michael': 'am_michael',
                'af_bella': 'af_bella',
                'af_nicole': 'af_nicole',
                'bf_emma': 'bf_emma'
            }
            
            kokoro_voice = voice_mapping.get(voice, voice)  # Use voice directly if not in mapping
            
            logging.info(f"Calling Replicate Kokoro API with voice: {kokoro_voice}, text length: {len(text)}")
            
            # Run the Replicate model with correct model reference
            output = replicate.run(
                "jaaari/kokoro-82m:f559560eb822dc509045f3921a1921234918b91739db4bf3daab2169b71c7a13",
                input={
                    "text": text,
                    "voice": kokoro_voice
                }
            )
            
            logging.info(f"Replicate API response type: {type(output)}")
            
            # Handle the file object returned by Replicate
            if output:
                # The output is a file object, write it directly to disk
                with open(output_path, 'wb') as f:
                    f.write(output.read())
                
                # Estimate duration (rough calculation)
                self.last_duration = len(text) * 0.08  # ~80ms per character
                logging.info(f"Successfully generated speech with Kokoro voice: {kokoro_voice}, saved to: {output_path}")
                return True
            else:
                logging.error("Replicate Kokoro API returned no output")
                raise Exception("Replicate API returned empty output")
                
        except Exception as e:
            logging.error(f"Error with Replicate Kokoro API: {str(e)}")
            raise Exception(f"Replicate TTS failed: {str(e)}")  # Raise instead of returning False
    
    def _generate_with_local_tts(self, text: str, output_path: str, voice: str) -> bool:
        """
        Generate speech using local TTS (pyttsx3)
        
        Args:
            text: Text to convert
            output_path: Path to save audio file
            voice: Voice to use
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import pyttsx3
            
            engine = pyttsx3.init()
            
            # Set voice properties
            voices = engine.getProperty('voices')
            if voices:
                engine.setProperty('voice', voices[0].id)
            
            engine.setProperty('rate', 150)  # Speed of speech
            engine.setProperty('volume', 0.9)  # Volume level
            
            # Save to file
            engine.save_to_file(text, output_path)
            engine.runAndWait()
            
            # Check if file was created
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                self.last_duration = len(text) * 0.08  # Estimate duration
                return True
            else:
                return False
                
        except ImportError:
            logging.warning("pyttsx3 not available, cannot use local TTS")
            return False
        except Exception as e:
            logging.error(f"Error with local TTS: {str(e)}")
            return False
    
    def _create_silent_audio(self, output_path: str, duration: float = 10.0) -> str:
        """
        Create a silent audio file as fallback
        
        Args:
            output_path: Path to save the silent audio
            duration: Duration in seconds
            
        Returns:
            Path to the created audio file
        """
        try:
            from services.v1.ffmpeg.ffmpeg_compose import FFmpegComposeService
            
            # Create silent audio using FFmpeg
            result = FFmpegComposeService.compose({
                'command': f'-f lavfi -i anullsrc=channel_layout=stereo:sample_rate=44100 -t {duration} -c:a mp3 "{output_path}"'
            })
            
            if result.get('success') and os.path.exists(output_path):
                self.last_duration = duration
                logging.info(f"Created silent audio: {output_path}")
                return output_path
            else:
                # If FFmpeg fails, create a minimal MP3 file
                return self._create_minimal_mp3(output_path)
                
        except Exception as e:
            logging.error(f"Error creating silent audio: {str(e)}")
            return self._create_minimal_mp3(output_path)
    
    def _create_minimal_mp3(self, output_path: str) -> str:
        """
        Create a minimal MP3 file as absolute fallback
        
        Args:
            output_path: Path to save the file
            
        Returns:
            Path to the created file
        """
        try:
            # Create a minimal MP3 header (silent)
            mp3_header = b'\xff\xfb\x90\x00' + b'\x00' * 100
            
            with open(output_path, 'wb') as f:
                f.write(mp3_header)
            
            self.last_duration = 1.0
            logging.warning(f"Created minimal MP3 file: {output_path}")
            return output_path
            
        except Exception as e:
            logging.error(f"Failed to create minimal MP3: {str(e)}")
            # Return the path anyway, let the calling code handle the missing file
            return output_path
    
    def get_last_duration(self) -> float:
        """
        Get the duration of the last generated speech
        
        Returns:
            Duration in seconds
        """
        return self.last_duration
    
    def estimate_duration(self, text: str) -> float:
        """
        Estimate speech duration for given text
        
        Args:
            text: Text to estimate duration for
            
        Returns:
            Estimated duration in seconds
        """
        # Rough estimation: ~150 words per minute, ~5 characters per word
        words = len(text) / 5
        duration = (words / 150) * 60
        return max(duration, 1.0)  # Minimum 1 second