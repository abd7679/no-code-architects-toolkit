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



import os
import logging
from services.file_management import download_file
from PIL import Image, ImageDraw, ImageFont
from config import LOCAL_STORAGE_PATH
import uuid

logger = logging.getLogger(__name__)

def process_meme_generation(image_url, text, job_id, font_size=30, font_color="black", font_family="Arial", text_position="top", webhook_url=None):
    """
    Generate a classic meme with white text bars at top/bottom and centered image on black background.
    
    Args:
        image_url (str): URL of the image to use as meme template
        text (str): Text to overlay on the image
        job_id (str): Unique job identifier
        font_size (int): Size of the font (default: 30)
        font_color (str): Color of the text (default: black)
        font_family (str): Font family to use (default: Arial)
        text_position (str): Position of text - 'top', 'bottom', 'center' (default: top)
        webhook_url (str): Optional webhook URL for completion notification
    
    Returns:
        str: Path to the generated meme image
    """
    try:
        # Download the image file
        image_path = download_file(image_url, LOCAL_STORAGE_PATH)
        logger.info(f"Downloaded image to {image_path}")

        # Open and process the image
        with Image.open(image_path) as original_img:
            # Convert to RGB if necessary
            if original_img.mode != 'RGB':
                original_img = original_img.convert('RGB')
            
            orig_width, orig_height = original_img.size
            logger.info(f"Original image dimensions: {orig_width}x{orig_height}")

            # Create meme canvas dimensions (standard meme format)
            canvas_width = 800
            text_bar_height = 100
            
            # Calculate image scaling to fit in the middle section
            available_height = 600 - (2 * text_bar_height)  # 400px for image
            available_width = canvas_width - 40  # 20px margin on each side
            
            # Scale image to fit while maintaining aspect ratio
            scale_w = available_width / orig_width
            scale_h = available_height / orig_height
            scale = min(scale_w, scale_h)
            
            new_width = int(orig_width * scale)
            new_height = int(orig_height * scale)
            
            # Resize the original image
            resized_img = original_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Create the meme canvas
            canvas_height = 600
            meme_canvas = Image.new('RGB', (canvas_width, canvas_height), 'black')
            
            # Create white text bars
            top_bar = Image.new('RGB', (canvas_width, text_bar_height), 'white')
            bottom_bar = Image.new('RGB', (canvas_width, text_bar_height), 'white')
            
            # Paste white bars
            meme_canvas.paste(top_bar, (0, 0))
            meme_canvas.paste(bottom_bar, (0, canvas_height - text_bar_height))
            
            # Center the image in the middle section
            img_x = (canvas_width - new_width) // 2
            img_y = text_bar_height + (available_height - new_height) // 2
            meme_canvas.paste(resized_img, (img_x, img_y))
            
            # Create drawing context
            draw = ImageDraw.Draw(meme_canvas)

            # Load font with smaller size
            try:
                # Try different font paths
                font_paths = [
                    f"fonts/{font_family}.ttf",
                    f"fonts/{font_family}-Regular.ttf", 
                    f"fonts/Arial.ttf",
                    "C:/Windows/Fonts/arial.ttf",  # Windows
                    "C:/Windows/Fonts/calibri.ttf",  # Windows fallback
                    "/System/Library/Fonts/Arial.ttf",  # macOS
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"  # Linux
                ]
                
                font = None
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        font = ImageFont.truetype(font_path, font_size)
                        logger.info(f"Using font: {font_path}")
                        break
                
                if font is None:
                    font = ImageFont.load_default()
                    logger.warning(f"No system fonts found, using default font")
                    
            except Exception as e:
                logger.warning(f"Could not load font {font_family}: {e}, using default")
                font = ImageFont.load_default()

            # Split text into lines if too long
            words = text.split()
            lines = []
            current_line = ""
            
            for word in words:
                test_line = current_line + (" " if current_line else "") + word
                bbox = draw.textbbox((0, 0), test_line, font=font)
                text_width = bbox[2] - bbox[0]
                
                if text_width <= canvas_width - 20:  # 10px margin on each side
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                        current_line = word
                    else:
                        lines.append(word)
            
            if current_line:
                lines.append(current_line)

            # Draw text on appropriate bar
            if text_position == "bottom":
                y_start = canvas_height - text_bar_height
            else:  # top or center (default to top)
                y_start = 0
            
            # Calculate vertical centering for text in the bar
            total_text_height = len(lines) * font_size
            y_offset = (text_bar_height - total_text_height) // 2
            
            for i, line in enumerate(lines):
                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]
                x = (canvas_width - text_width) // 2
                y = y_start + y_offset + (i * font_size)
                
                draw.text((x, y), line, font=font, fill=font_color)

            # Prepare the output path
            output_path = os.path.join(LOCAL_STORAGE_PATH, f"{job_id}_meme.png")

            # Save the meme
            meme_canvas.save(output_path, 'PNG')
            logger.info(f"Meme saved to: {output_path}")
        
        # Clean up the input image
        if os.path.exists(image_path):
            os.remove(image_path)
            logger.info(f"Cleaned up input image: {image_path}")
        
        return output_path
        
    except Exception as e:
        logger.error(f"Error in meme generation: {str(e)}", exc_info=True)
        # Clean up files on error
        if 'image_path' in locals() and os.path.exists(image_path):
            os.remove(image_path)
        if 'output_path' in locals() and os.path.exists(output_path):
            os.remove(output_path)
        raise