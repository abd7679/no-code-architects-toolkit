# Copyright (c) 2025 Stephen G. Pope
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program; if not, write to the Free Software Foundation, Inc.,
# 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.



from flask import Blueprint
from app_utils import *
import logging
from services.v1.image.meme_generator import process_meme_generation
from services.authentication import authenticate
from services.cloud_storage import upload_file

v1_image_meme_generator_bp = Blueprint('v1_image_meme_generator', __name__)
logger = logging.getLogger(__name__)

@v1_image_meme_generator_bp.route('/v1/image/meme/generate', methods=['POST'])
@authenticate
@validate_payload({
    "type": "object",
    "properties": {
        "image_url": {"type": "string", "format": "uri"},
        "text": {"type": "string", "minLength": 1, "maxLength": 200},
        "font_size": {"type": "integer", "minimum": 20, "maximum": 200},
        "font_color": {"type": "string"},
        "font_family": {"type": "string"},
        "text_position": {"type": "string", "enum": ["top", "bottom", "center"]},
        "webhook_url": {"type": "string", "format": "uri"},
        "id": {"type": "string"}
    },
    "required": ["image_url", "text"],
    "additionalProperties": False
})
@queue_task_wrapper(bypass_queue=False)
def generate_meme(job_id, data):
    image_url = data.get('image_url')
    text = data.get('text')
    font_size = data.get('font_size', 60)
    font_color = data.get('font_color', 'white')
    font_family = data.get('font_family', 'Arial')
    text_position = data.get('text_position', 'top')
    webhook_url = data.get('webhook_url')
    id = data.get('id')

    logger.info(f"Job {job_id}: Received meme generation request for {image_url} with text: {text}")

    try:
        # Process meme generation
        output_filename = process_meme_generation(
            image_url, text, job_id, font_size, font_color, font_family, text_position, webhook_url
        )

        # Try to upload to cloud storage, fallback to local path if not configured
        try:
            cloud_url = upload_file(output_filename)
            logger.info(f"Job {job_id}: Generated meme uploaded to cloud storage: {cloud_url}")
            return cloud_url, "/v1/image/meme/generate", 200
        except Exception as upload_error:
            logger.warning(f"Job {job_id}: Cloud storage upload failed: {str(upload_error)}, returning local path")
            # Return the local file path as a fallback
            return f"file://{output_filename}", "/v1/image/meme/generate", 200
        
    except Exception as e:
        logger.error(f"Job {job_id}: Error processing meme generation: {str(e)}", exc_info=True)
        return str(e), "/v1/image/meme/generate", 500