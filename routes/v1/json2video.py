# Copyright (c) 2025 Stephen G. Pope

from flask import Blueprint, request, jsonify
import logging
from services.v1.json2video.json2video_service import Json2VideoService
from services.authentication import authenticate
from app_utils import validate_payload, queue_task_wrapper

json2video_bp = Blueprint('json2video', __name__)

# JSON schema for validation
json2video_schema = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "niche": {"type": "string"},
        "speech_text": {"type": "string"},
        "library_path": {"type": "string"},
        "clip_count": {"type": "integer", "minimum": 1, "maximum": 10},
        "clip_duration": {"type": "number", "minimum": 1, "maximum": 30},
        "captions": {"type": "boolean"},
        "output": {"type": "string", "enum": ["mp4", "avi", "mov"]}
    },
    "required": ["id", "niche", "speech_text", "library_path"]
}

@json2video_bp.route('/v1/json2video', methods=['POST'])
@authenticate
@validate_payload(json2video_schema)
@queue_task_wrapper(bypass_queue=False)
def json2video(job_id, data):
    """
    Generate video from JSON configuration
    
    Expected JSON structure:
    {
        "id": "unique_id",
        "webhook_url": "optional_webhook_url",
        "niche": "niche_folder_name",
        "speech_text": "Text to convert to speech",
        "clip_count": 3,
        "clip_duration": 10,
        "library_path": "path/to/video/library",
        "captions": {
            "enabled": true,
            "style": "modern"
        },
        "output": {
            "format": "mp4",
            "resolution": "1080x1920"
        }
    }
    """
    try:
        # Set defaults
        data.setdefault('clip_count', 3)
        data.setdefault('clip_duration', 5)
        data.setdefault('captions', True)
        data.setdefault('output', 'mp4')
        
        # Process the request
        result = Json2VideoService.generate_video(data)
        
        return result, "/v1/json2video", 200
        
    except Exception as e:
        logging.error(f"Error in json2video endpoint: {str(e)}")
        return str(e), "/v1/json2video", 500