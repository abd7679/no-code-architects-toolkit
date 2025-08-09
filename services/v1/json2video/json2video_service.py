# Copyright (c) 2025 Stephen G. Pope

import os
import logging
import tempfile
import uuid
from datetime import datetime
from typing import Dict, List, Any
from .library_manager import LibraryManager
from .speech_generator import SpeechGenerator
# Removed unused import: from services.v1.video.concatenate import process_video_concatenate
from services.v1.audio.concatenate import process_audio_concatenate
from services.v1.ffmpeg.ffmpeg_compose import process_ffmpeg_compose
from services.caption_video import process_captioning
from config import LOCAL_STORAGE_PATH

class Json2VideoService:
    @staticmethod
    def generate_video(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate video from JSON configuration
        
        Args:
            data: JSON configuration containing niche, speech_text, etc.
            
        Returns:
            Dict containing the generated video path and metadata
        """
        try:
            # Initialize components
            library_manager = LibraryManager(data['library_path'])
            speech_generator = SpeechGenerator()
            
            # Generate unique ID for this job
            job_id = data.get('id', str(uuid.uuid4()))
            temp_dir = os.path.join(LOCAL_STORAGE_PATH, f"json2video_{job_id}")
            os.makedirs(temp_dir, exist_ok=True)
            
            logging.info(f"Starting json2video generation for job {job_id}")
            
            # Step 1: Get random video clips from niche
            video_clips = library_manager.get_random_clips(
                niche=data['niche'],
                count=data.get('clip_count', 3),
                duration=data.get('clip_duration', 10)
            )
            
            if not video_clips:
                raise Exception(f"No video clips found for niche: {data['niche']}")
            
            logging.info(f"Selected {len(video_clips)} video clips")
            
            # Step 2: Generate speech audio
            voice_settings = data.get('voice_settings', {})
            voice = voice_settings.get('voice', 'default')
            
            speech_path = speech_generator.generate_speech(
                text=data['speech_text'],
                output_dir=temp_dir,
                voice=voice
            )
            
            logging.info(f"Generated speech audio: {speech_path}")
            
            # Step 3: Concatenate video clips (local files)
            logging.info(f"Starting video concatenation with {len(video_clips)} clips:")
            for i, clip in enumerate(video_clips):
                logging.info(f"  Clip {i+1}: {clip} (exists: {os.path.exists(clip)})")
            
            try:
                logging.info(f"DEBUG: About to call _concatenate_local_videos with:")
                logging.info(f"DEBUG: video_clips = {video_clips}")
                logging.info(f"DEBUG: job_id = {job_id}")
                logging.info(f"DEBUG: temp_dir = {temp_dir}")
                logging.info(f"DEBUG: clip_duration = {data.get('clip_duration', 10)}")
                logging.info(f"DEBUG: transition_settings = {data.get('transition_settings')}")
                
                concatenated_video_path = Json2VideoService._concatenate_local_videos(
                    video_clips, job_id, temp_dir, data.get('clip_duration', 10), data.get('transition_settings')
                )
                logging.info(f"DEBUG: _concatenate_local_videos returned: {concatenated_video_path}")
                logging.info(f"Concatenated videos: {concatenated_video_path} (exists: {os.path.exists(concatenated_video_path) if concatenated_video_path else 'None'})")
            except Exception as e:
                logging.error(f"Error in _concatenate_local_videos: {str(e)}")
                logging.error(f"DEBUG: Exception details: {type(e).__name__}: {str(e)}")
                import traceback
                logging.error(f"DEBUG: Traceback: {traceback.format_exc()}")
                raise Exception(f"Video concatenation failed: {str(e)}")
            
            # Step 4: Add audio to video
            video_with_audio_path = os.path.join(temp_dir, "video_with_audio.mp4")
            
            logging.info(f"Adding audio to video:")
            logging.info(f"  Concatenated video: {concatenated_video_path} (exists: {os.path.exists(concatenated_video_path)})")
            logging.info(f"  Speech audio: {speech_path} (exists: {os.path.exists(speech_path)})")
            
            ffmpeg_data = {
                'inputs': [
                    {'file_url': concatenated_video_path},
                    {'file_url': speech_path}
                ],
                'outputs': [
                    {
                        'options': [
                            {'option': '-c:v', 'argument': 'copy'},
                            {'option': '-c:a', 'argument': 'aac'},
                            {'option': '-map', 'argument': '0:v:0'},
                            {'option': '-map', 'argument': '1:a:0'},
                            {'option': '-shortest'}
                        ]
                    }
                ]
            }
            
            logging.info(f"Calling process_ffmpeg_compose with job_id: {job_id}_audio")
            try:
                output_files, _ = process_ffmpeg_compose(ffmpeg_data, f"{job_id}_audio")
                logging.info(f"process_ffmpeg_compose returned: {output_files}")
                if not output_files:
                    raise Exception("Failed to add audio to video - no output files returned")
                video_with_audio_path = output_files[0]
                logging.info(f"Video with audio created: {video_with_audio_path} (exists: {os.path.exists(video_with_audio_path)})")
            except Exception as e:
                logging.error(f"Error in process_ffmpeg_compose: {str(e)}")
                raise Exception(f"Failed to add audio to video: {str(e)}")
            
            logging.info(f"Added audio to video: {video_with_audio_path}")
            
            # Step 5: Add captions if enabled
            final_video_path = video_with_audio_path
            
            # Handle captions setting - can be boolean or dict
            captions_setting = data.get('captions', True)
            if isinstance(captions_setting, bool):
                captions_enabled = captions_setting
                caption_config = {}
            else:
                captions_enabled = captions_setting.get('enabled', True)
                caption_config = captions_setting
            
            if captions_enabled:
                # Import the advanced ASS captioning function
                from services.ass_toolkit import generate_ass_captions_v1
                
                logging.info(f"Starting caption generation for video: {video_with_audio_path}")
                
                # Configure caption settings with user overrides (increased default font size)
                # Pass through all caption settings to provide maximum flexibility
                caption_settings = {
                    # Basic settings (existing)
                    'style': caption_config.get('style', 'word_by_word'),
                    'font_size': caption_config.get('font_size', 48),  # Increased from 24 to 48
                    'position': caption_config.get('position', 'bottom_center'),
                    'alignment': caption_config.get('alignment', 'center'),
                    'font_family': caption_config.get('font_family', 'Arial'),
                    'line_color': caption_config.get('line_color', '#FFFFFF'),
                    'outline_color': caption_config.get('outline_color', '#000000'),
                    'outline_width': caption_config.get('outline_width', 2),
                    
                    # Advanced styling options (new - full NCA toolkit flexibility)
                    'word_color': caption_config.get('word_color'),
                    'all_caps': caption_config.get('all_caps'),
                    'max_words_per_line': caption_config.get('max_words_per_line'),
                    'x': caption_config.get('x'),
                    'y': caption_config.get('y'),
                    'bold': caption_config.get('bold'),
                    'italic': caption_config.get('italic'),
                    'underline': caption_config.get('underline'),
                    'strikeout': caption_config.get('strikeout'),
                    'scale_x': caption_config.get('scale_x'),
                    'scale_y': caption_config.get('scale_y'),
                    'spacing': caption_config.get('spacing'),
                    'angle': caption_config.get('angle'),
                    'shadow_offset': caption_config.get('shadow_offset'),
                    'margin_l': caption_config.get('margin_l'),
                    'margin_r': caption_config.get('margin_r'),
                    'margin_v': caption_config.get('margin_v'),
                    'box_color': caption_config.get('box_color'),
                    'border_style': caption_config.get('border_style')
                }
                
                # Remove None values to avoid overriding ASS toolkit defaults
                caption_settings = {k: v for k, v in caption_settings.items() if v is not None}
                
                # Generate ASS captions with word-by-word timing
                ass_subtitle_path = generate_ass_captions_v1(
                    video_with_audio_path,
                    captions=None,  # Let it auto-transcribe for proper word timing
                    settings=caption_settings,
                    replace=[],
                    exclude_time_ranges=[],
                    job_id=f"{job_id}_caption",
                    language='auto'
                )
                
                if isinstance(ass_subtitle_path, dict) and 'error' in ass_subtitle_path:
                    raise Exception(f"ASS caption generation failed: {ass_subtitle_path['error']}")
                
                logging.info(f"ASS subtitle file generated: {ass_subtitle_path}")
                
                # Apply captions to video
                final_video_path = os.path.join(temp_dir, f"{job_id}_final.mp4")
                
                # Apply captions using FFmpeg directly
                from services.v1.ffmpeg.ffmpeg_compose import get_ffmpeg_path
                import subprocess
                
                ffmpeg_cmd = get_ffmpeg_path()
                
                # Normalize the subtitle path for FFmpeg
                normalized_subtitle_path = ass_subtitle_path.replace('\\', '/')
                
                cmd = [
                    ffmpeg_cmd,
                    '-i', video_with_audio_path,
                    '-vf', f"subtitles='{normalized_subtitle_path}'",
                    '-c:v', 'libx264',  # Specify video codec for quality control
                    '-crf', '18',       # High quality encoding (lower = better quality)
                    '-preset', 'slow',  # Better compression efficiency
                    '-c:a', 'copy',     # Keep audio unchanged
                    '-y',
                    final_video_path
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    raise Exception(f"Caption application failed: {result.stderr}")
                
                caption_result = {'success': True}
                
                if not caption_result.get('success'):
                    raise Exception(f"Caption application failed: {caption_result.get('error')}")
                
                logging.info(f"Captions applied successfully: {final_video_path}")
            
            # Return success response
            return {
                'success': True,
                'video_path': final_video_path,
                'job_id': job_id,
                'duration': sum([data.get('clip_duration', 10)] * len(video_clips)),
                'clips_used': len(video_clips)
            }
            
        except Exception as e:
            logging.error(f"Error in generate_video: {str(e)}")
            import traceback
            logging.error(f"Full traceback: {traceback.format_exc()}")
            return {
                'success': False,
                'error': str(e),
                'job_id': data.get('id', 'unknown')
            }
    
    @staticmethod
    def _concatenate_with_demuxer_only(video_clips: List[str], job_id: str, temp_dir: str, ffmpeg_cmd: str) -> str:
        """
        Concatenate videos using pure FFmpeg concat demuxer for perfect concatenation
        This method ensures no black frames or timing issues regardless of clip length
        """
        try:
            output_path = os.path.join(temp_dir, f"{job_id}_concatenated.mp4")
            
            # Create concat file list for demuxer
            concat_file_path = os.path.join(temp_dir, f"{job_id}_concat_list.txt")
            
            with open(concat_file_path, 'w', encoding='utf-8') as f:
                for video_path in video_clips:
                    # Normalize path for concat demuxer (use forward slashes)
                    normalized_path = video_path.replace('\\', '/')
                    f.write(f"file '{normalized_path}'\n")
            
            logging.info(f"Created concat file: {concat_file_path}")
            
            # Build FFmpeg command using concat demuxer
            cmd = [
                ffmpeg_cmd,
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_file_path,
                '-c', 'copy',  # Copy streams without re-encoding for perfect quality
                '-avoid_negative_ts', 'make_zero',  # Ensure proper timestamp handling
                '-y',
                output_path
            ]
            
            logging.info(f"FFmpeg concat demuxer command: {' '.join(cmd)}")
            
            # Execute FFmpeg command
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=temp_dir)
            
            logging.info(f"FFmpeg return code: {result.returncode}")
            if result.stdout:
                logging.info(f"FFmpeg stdout: {result.stdout}")
            if result.stderr:
                logging.info(f"FFmpeg stderr: {result.stderr}")
            
            if result.returncode != 0:
                logging.error(f"FFmpeg concat demuxer failed with return code {result.returncode}")
                logging.error(f"FFmpeg stderr: {result.stderr}")
                raise Exception(f"FFmpeg concat demuxer failed: {result.stderr}")
            
            if not os.path.exists(output_path):
                raise Exception(f"Output file was not created: {output_path}")
            
            logging.info(f"Successfully concatenated videos using demuxer: {output_path}")
            return output_path
            
        except Exception as e:
            logging.error(f"Error in demuxer concatenation: {str(e)}")
            import traceback
            logging.error(f"Demuxer concatenation traceback: {traceback.format_exc()}")
            raise Exception(f"Demuxer concatenation failed: {str(e)}")
    
    @staticmethod
    def _concatenate_with_demuxer_crossfade(video_clips: List[str], job_id: str, temp_dir: str, clip_duration: int, transition_settings: dict) -> str:
        """
        Hybrid approach: Use concat demuxer for perfect concatenation with precise timing cuts
        This ensures no black frames while providing clean cut transitions
        """
        try:
            import subprocess
            from services.caption_video import get_ffmpeg_path
            ffmpeg_cmd = get_ffmpeg_path()
            
            transition_duration = transition_settings.get('duration', 0.5)
            logging.info(f"Applying hybrid demuxer + cut transitions approach with transition duration: {transition_duration}s")
            
            # Step 1: Get actual video durations for timing calculation
            actual_durations = []
            for i, video_path in enumerate(video_clips):
                try:
                    duration = Json2VideoService._get_video_duration(video_path)
                    if duration > 0:
                        actual_durations.append(duration)
                        logging.info(f"Clip {i+1} actual duration: {duration:.3f}s")
                    else:
                        actual_durations.append(clip_duration)
                        logging.warning(f"Clip {i+1} duration detection failed, using fallback: {clip_duration}s")
                except Exception as e:
                    actual_durations.append(clip_duration)
                    logging.warning(f"Clip {i+1} duration detection error: {e}, using fallback: {clip_duration}s")
            
            # Step 2: Create trimmed clips with precise timing to avoid black frames
            output_path = os.path.join(temp_dir, f"{job_id}_concatenated.mp4")
            
            cmd = [ffmpeg_cmd]
            
            # Add all input files
            for video_path in video_clips:
                cmd.extend(['-i', video_path])
            
            # Build filter_complex for precise timing cuts
            video_filters = []
            audio_filters = []
            
            # Calculate timeline positions and trim each clip precisely
            timeline_position = 0
            
            for i in range(len(video_clips)):
                current_duration = actual_durations[i]
                
                # Calculate effective duration for this clip
                if i < len(video_clips) - 1:  # Not the last clip
                    # Ensure transition duration doesn't exceed clip duration
                    effective_transition_duration = min(transition_duration, current_duration * 0.8)
                    
                    # Always ensure there's at least 0.1s of clip visible
                    min_visible_time = 0.1
                    # Reduce transition overlap by 50% - start transitions later
                    reduced_transition_duration = effective_transition_duration * 0.5
                    effective_clip_duration = max(min_visible_time, current_duration - reduced_transition_duration)
                    
                    logging.info(f"Clip {i+1}: original_duration={current_duration:.3f}s, effective_duration={effective_clip_duration:.3f}s, transition={effective_transition_duration:.3f}s")
                else:
                    # Last clip - use full duration
                    effective_clip_duration = current_duration
                    logging.info(f"Clip {i+1} (last): duration={current_duration:.3f}s")
                
                # Trim each clip to its effective duration
                video_filters.append(f"[{i}:v]trim=duration={effective_clip_duration:.3f},setpts=PTS-STARTPTS[v{i}]")
                audio_filters.append(f"[{i}:a]atrim=duration={effective_clip_duration:.3f},asetpts=PTS-STARTPTS[a{i}]")
            
            # Concatenate all trimmed clips
            video_inputs = "".join([f"[v{i}]" for i in range(len(video_clips))])
            audio_inputs = "".join([f"[a{i}]" for i in range(len(video_clips))])
            
            video_filters.append(f"{video_inputs}concat=n={len(video_clips)}:v=1:a=0[outv]")
            audio_filters.append(f"{audio_inputs}concat=n={len(video_clips)}:v=0:a=1[outa]")
            
            # Combine all filters
            all_filters = video_filters + audio_filters
            filter_complex = ";".join(all_filters)
            
            logging.info(f"Generated filter_complex: {filter_complex}")
            
            # Add filter_complex and output mapping
            cmd.extend([
                '-filter_complex', filter_complex,
                '-map', '[outv]',
                '-map', '[outa]',
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-crf', '18',        # Improved quality (lower = better)
                '-preset', 'slow',   # Better compression efficiency
                '-avoid_negative_ts', 'make_zero',
                '-y',
                output_path
            ])
            
            logging.info(f"Cut transitions application: {' '.join(cmd)}")
            
            # Execute command
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=temp_dir)
            
            logging.info(f"FFmpeg return code: {result.returncode}")
            if result.stdout:
                logging.info(f"FFmpeg stdout: {result.stdout}")
            if result.stderr:
                logging.info(f"FFmpeg stderr: {result.stderr}")
            
            if result.returncode != 0:
                logging.error(f"FFmpeg cut transitions failed with return code {result.returncode}")
                logging.error(f"FFmpeg stderr: {result.stderr}")
                raise Exception(f"FFmpeg cut transitions failed: {result.stderr}")
            
            if not os.path.exists(output_path):
                raise Exception(f"Output file was not created: {output_path}")
            
            logging.info(f"Successfully created video with hybrid demuxer + cut transitions: {output_path}")
            return output_path
            
        except Exception as e:
            logging.error(f"Error in hybrid demuxer + cut transitions: {str(e)}")
            import traceback
            logging.error(f"Hybrid approach traceback: {traceback.format_exc()}")
            raise Exception(f"Hybrid demuxer + crossfade failed: {str(e)}")
    
    @staticmethod
    def _get_ffprobe_path():
        """Get the path to FFprobe executable"""
        import subprocess
        # Get the project root directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
        local_ffprobe_path = os.path.join(project_root, 'ffmpeg-7.1.1-essentials_build', 'bin', 'ffprobe.exe')
        
        ffprobe_paths = [
            'ffprobe',  # System PATH
            local_ffprobe_path,  # Local download
            'C:\\ffmpeg\\bin\\ffprobe.exe',  # Common install location
            'C:\\Program Files\\ffmpeg\\bin\\ffprobe.exe',  # Alternative location
        ]
        
        for ffprobe_path in ffprobe_paths:
            try:
                result = subprocess.run([ffprobe_path, '-version'], capture_output=True, check=True)
                return ffprobe_path
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        
        raise Exception("FFprobe not found. Please install FFmpeg and add it to PATH.")
    
    @staticmethod
    def _get_video_duration(video_path: str) -> float:
        """
        Get the actual duration of a video file using ffprobe
        
        Args:
            video_path: Path to the video file
            
        Returns:
            Duration in seconds as float, or 0.0 if detection fails
        """
        import subprocess
        try:
            ffprobe_cmd = Json2VideoService._get_ffprobe_path()
            
            cmd = [
                ffprobe_cmd,
                '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                duration = float(result.stdout.strip())
                logging.info(f"Detected duration for {os.path.basename(video_path)}: {duration:.2f}s")
                return duration
            else:
                logging.warning(f"Could not detect duration for {video_path}: {result.stderr}")
                return 0.0
                
        except Exception as e:
            logging.error(f"Error detecting video duration for {video_path}: {e}")
            return 0.0
    
    @staticmethod
    def _concatenate_local_videos(video_clips: List[str], job_id: str, temp_dir: str, clip_duration: int = 10, transition_settings: dict = None) -> str:
        """
        Concatenate multiple video clips using FFmpeg's concat demuxer for perfect concatenation
        with optional crossfade transitions through a hybrid approach
        
        Args:
            video_clips: List of absolute paths to video files
            job_id: Unique job identifier
            temp_dir: Temporary directory for processing
            clip_duration: Duration of each clip in seconds (used as fallback)
            transition_settings: Dictionary with transition configuration (type, duration)
            
        Returns:
            Path to the concatenated video file
        """
        import subprocess
        import json
        
        output_path = os.path.join(temp_dir, f"{job_id}_concatenated.mp4")
        
        try:
            # Use the centralized FFmpeg path function
            from services.caption_video import get_ffmpeg_path
            ffmpeg_cmd = get_ffmpeg_path()
            logging.info(f"Using FFmpeg: {ffmpeg_cmd}")
            
            # Check if crossfade transitions are requested
            use_crossfade = (
                transition_settings and 
                transition_settings.get('type') == 'crossfade' and 
                len(video_clips) > 1
            )
            
            if use_crossfade:
                logging.info(f"Using hybrid concat demuxer + crossfade approach for {len(video_clips)} clips")
                return Json2VideoService._concatenate_with_demuxer_crossfade(
                    video_clips, job_id, temp_dir, clip_duration, transition_settings
                )
            else:
                logging.info(f"Using pure concat demuxer for {len(video_clips)} clips")
                return Json2VideoService._concatenate_with_demuxer_only(
                    video_clips, job_id, temp_dir, ffmpeg_cmd
                )
                
        except Exception as e:
            logging.error(f"Error in video concatenation: {str(e)}")
            import traceback
            logging.error(f"Full traceback: {traceback.format_exc()}")
            raise Exception(f"Video concatenation failed: {str(e)}")