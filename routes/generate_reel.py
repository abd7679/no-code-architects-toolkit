# Copyright (c) 2025 Stephen G. Pope
# SaaS Reel Generation API - Replicates test_crossfade_in_action.py functionality

from flask import Blueprint, request, jsonify
import logging
import uuid
import os
from services.v1.json2video.json2video_service import Json2VideoService
from app_utils import queue_task_wrapper

generate_reel_bp = Blueprint('generate_reel', __name__)

@generate_reel_bp.route('/api/generate-reel', methods=['POST'])
@queue_task_wrapper(bypass_queue=False)
def generate_reel_endpoint(job_id, data):
    """Generate a reel based on frontend data"""
    try:
        if not data or 'frontend_data' not in data:
            return {'error': 'Missing frontend_data'}, 400
            
        frontend_data = data['frontend_data']
        
        # For now, return a success response
        # TODO: Implement actual reel generation logic
        response_data = {
            'status': 'success',
            'message': 'Reel generation request received',
            'job_id': job_id,
            'data': frontend_data
        }
        return response_data, 200, {}
        
    except Exception as e:
        return {'error': str(e)}, 500, {}

def generate_reel_core(job_id, data):
    """
    Generate video reel from frontend form data
    
    This API replicates the exact functionality of test_crossfade_in_action.py
    but accepts dynamic parameters from the frontend form.
    
    Expected JSON structure from frontend:
    {
        "script": "Your video script text here...",
        "niche": "tech",
        "clip_count": 6,
        "clip_duration": 20,
        
        // Caption settings
        "captions_enabled": true,
        "caption_font_size": 75,
        "caption_style": "highlight",
        "caption_position": "bottom_center",
        "caption_alignment": "center",
        "caption_font": "Arial",
        "caption_color": "#FFFFFF",
        "caption_outline_color": "#000000",
        "caption_word_color": "#00FFFF",
        "caption_outline_width": 3,
        "max_words_per_line": 3,
        "caption_bold": true,
        "caption_italic": false,
        
        // Voice settings
        "voice": "am_adam",
        "voice_speed": 0.9,
        "voice_pitch": 0.0,
        "voice_volume": 1.0,
        "voice_stability": 0.5,
        "voice_similarity_boost": 0.75,
        "voice_style": 0.0,
        "voice_speaker_boost": true,
        
        // Transition settings
        "transition_type": "crossfade",
        "transition_duration": 1.0,
        "transition_easing": "linear",
        "transition_direction": "auto",
        "transition_intensity": 1.0,
        "transition_preserve_audio": true,
        "transition_blend_mode": "normal"
    }
    """
    try:
        logging.info(f"Starting reel generation for job {job_id}")
        
        # Validate required fields
        if not data.get('script'):
            return {"success": False, "error": "Script text is required"}, "/api/generate-reel", 400
            
        if not data.get('niche'):
            return {"success": False, "error": "Niche is required"}, "/api/generate-reel", 400
        
        # Convert frontend form data to the exact config format used in test_crossfade_in_action.py
        config = {
            "id": job_id,
            "niche": data.get('niche', 'tech'),
            "speech_text": data.get('script', ''),
            "library_path": "c:/Users/LENOVO/Downloads/revideo/no-code-architects-toolkit/video_library",
            "clip_count": data.get('clip_count', 6),
            "clip_duration": data.get('clip_duration', 20),
            
            "captions": {
                "enabled": data.get('captions_enabled', True),
                "font_size": data.get('caption_font_size', 75),
                "style": data.get('caption_style', 'highlight'),
                "position": data.get('caption_position', 'bottom_center'),
                "alignment": data.get('caption_alignment', 'center'),
                "font_family": data.get('caption_font', 'Arial'),
                "line_color": data.get('caption_color', '#FFFFFF'),
                "outline_color": data.get('caption_outline_color', '#000000'),
                "word_color": data.get('caption_word_color', '#00FFFF'),
                "outline_width": data.get('caption_outline_width', 3),
                "max_words_per_line": data.get('max_words_per_line', 3),
                "bold": data.get('caption_bold', True),
                "italic": data.get('caption_italic', False),
                "underline": data.get('caption_underline', False),
                "strikeout": data.get('caption_strikeout', False),
                "scale_x": data.get('caption_scale_x', 100),
                "scale_y": data.get('caption_scale_y', 100),
                "spacing": data.get('caption_spacing', 0),
                "angle": data.get('caption_angle', 0),
                "shadow_offset": data.get('caption_shadow_offset', 4),
                "margin_l": data.get('caption_margin_l', 20),
                "margin_r": data.get('caption_margin_r', 20),
                "margin_v": data.get('caption_margin_v', 20),
                "box_color": data.get('caption_box_color', '#000000'),
                "border_style": data.get('caption_border_style', 1)
            },
            
            "voice_settings": {
                "voice": data.get('voice', 'am_adam'),
                "speed": data.get('voice_speed', 0.9),
                "pitch": data.get('voice_pitch', 0.0),
                "volume": data.get('voice_volume', 1.0),
                "stability": data.get('voice_stability', 0.5),
                "similarity_boost": data.get('voice_similarity_boost', 0.75),
                "style": data.get('voice_style', 0.0),
                "use_speaker_boost": data.get('voice_speaker_boost', True)
            },
            
            "transition_settings": {
                "type": data.get('transition_type', 'crossfade'),
                "duration": data.get('transition_duration', 1.0),
                "easing": data.get('transition_easing', 'linear'),
                "direction": data.get('transition_direction', 'auto'),
                "intensity": data.get('transition_intensity', 1.0),
                "preserve_audio": data.get('transition_preserve_audio', True),
                "blend_mode": data.get('transition_blend_mode', 'normal')
            }
        }
        
        # Add optional advanced settings if provided
        if any(key.startswith('output_') for key in data.keys()):
            config["output"] = {
                "format": data.get('output_format', 'mp4'),
                "resolution": data.get('output_resolution', '1080x1920'),
                "quality": data.get('output_quality', 'high'),
                "fps": data.get('output_fps', 30),
                "bitrate": data.get('output_bitrate', 'auto'),
                "codec": data.get('output_codec', 'h264')
            }
            
        if any(key.startswith('audio_') for key in data.keys()):
            config["audio_settings"] = {
                "background_music": data.get('audio_background_music', False),
                "music_volume": data.get('audio_music_volume', 0.3),
                "audio_effects": data.get('audio_effects', []),
                "fade_in": data.get('audio_fade_in', 0.5),
                "fade_out": data.get('audio_fade_out', 0.5)
            }
        
        logging.info(f"Configuration prepared for job {job_id}: niche={config['niche']}, clips={config['clip_count']}, duration={config['clip_duration']}s")
        
        # Use the EXACT same service as test_crossfade_in_action.py
        service = Json2VideoService()
        result = service.generate_video(config)
        
        if result and result.get('success'):
            video_path = result.get('video_path')
            
            # Get file info
            file_size_mb = 0
            if video_path and os.path.exists(video_path):
                file_size_mb = os.path.getsize(video_path) / (1024 * 1024)
            
            success_response = {
                "success": True,
                "video_path": video_path,
                "video_url": video_path,  # For frontend compatibility
                "job_id": job_id,
                "file_size_mb": round(file_size_mb, 2),
                "config_used": {
                    "niche": config['niche'],
                    "clip_count": config['clip_count'],
                    "clip_duration": config['clip_duration'],
                    "transition_duration": config['transition_settings']['duration']
                },
                "message": "Video reel generated successfully!"
            }
            
            logging.info(f"SUCCESS: Video generated for job {job_id} at {video_path} ({file_size_mb:.2f} MB)")
            return success_response, "/api/generate-reel", 200
            
        else:
            error_msg = result.get('error', 'Unknown error occurred') if result else 'Video generation failed'
            logging.error(f"FAILED: Video generation for job {job_id}: {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "job_id": job_id
            }, "/api/generate-reel", 500
            
    except Exception as e:
        logging.error(f"EXCEPTION in generate_reel for job {job_id}: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": f"Internal server error: {str(e)}",
            "job_id": job_id
        }, "/api/generate-reel", 500

@generate_reel_bp.route('/api/generate-reel/test', methods=['GET'])
def test_generate_reel():
    """
    Test endpoint to verify the API is working
    """
    return {
        "status": "API is working",
        "endpoint": "/api/generate-reel",
        "method": "POST",
        "description": "SaaS Reel Generation API - Replicates test_crossfade_in_action.py functionality"
    }, 200

@generate_reel_bp.route('/api/generate-reel/config-template', methods=['GET'])
def get_config_template():
    """
    Get a template of the expected configuration structure
    """
    template = {
        "script": "Your video script text here...",
        "niche": "tech",
        "clip_count": 6,
        "clip_duration": 20,
        
        "captions_enabled": True,
        "caption_font_size": 75,
        "caption_style": "highlight",
        "caption_position": "bottom_center",
        "caption_alignment": "center",
        "caption_font": "Arial",
        "caption_color": "#FFFFFF",
        "caption_outline_color": "#000000",
        "caption_word_color": "#00FFFF",
        "caption_outline_width": 3,
        "max_words_per_line": 3,
        "caption_bold": True,
        "caption_italic": False,
        
        "voice": "am_adam",
        "voice_speed": 0.9,
        "voice_pitch": 0.0,
        "voice_volume": 1.0,
        "voice_stability": 0.5,
        "voice_similarity_boost": 0.75,
        "voice_style": 0.0,
        "voice_speaker_boost": True,
        
        "transition_type": "crossfade",
        "transition_duration": 1.0,
        "transition_easing": "linear",
        "transition_direction": "auto",
        "transition_intensity": 1.0,
        "transition_preserve_audio": True,
        "transition_blend_mode": "normal"
    }
    
    return {
        "template": template,
        "available_options": {
            "niches": ["tech", "business", "cooking", "education", "fitness", "gaming", "lifestyle", "travel"],
            "caption_styles": ["classic", "karaoke", "highlight", "underline", "word_by_word"],
            "caption_positions": ["top_left", "top_center", "top_right", "middle_left", "middle_center", "middle_right", "bottom_left", "bottom_center", "bottom_right"],
            "voices": ["am_adam", "af_bella", "af_sarah", "am_michael"],
            "transition_types": ["crossfade", "fade", "slide", "zoom", "dissolve"],
            "transition_easings": ["linear", "ease_in", "ease_out", "ease_in_out"]
        }
    }, 200