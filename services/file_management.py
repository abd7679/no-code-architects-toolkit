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
import uuid
import requests
from urllib.parse import urlparse, parse_qs
import mimetypes

def get_extension_from_url(url):
    """Extract file extension from URL or content type.
    
    Args:
        url (str): The URL to extract the extension from
        
    Returns:
        str: The file extension including the dot (e.g., '.jpg')
        
    Raises:
        ValueError: If no valid extension can be determined from the URL or content type
    """
    # Check if it's a local file path first
    if os.path.exists(url):
        ext = os.path.splitext(url)[1].lower()
        if ext:
            return ext
        # If local file has no extension, default to .mp4 for video files
        return '.mp4'
    
    # First try to get extension from URL
    parsed_url = urlparse(url)
    path = parsed_url.path
    if path:
        ext = os.path.splitext(path)[1].lower()
        if ext:
            return ext

    # If no extension in URL, try to determine from content type
    # Only make HTTP request for actual URLs, not local file paths
    if url.startswith(('http://', 'https://')):
        try:
            response = requests.head(url, allow_redirects=True)
            content_type = response.headers.get('content-type', '').split(';')[0]
            ext = mimetypes.guess_extension(content_type)
            if ext:
                return ext.lower()
        except:
            pass

    # If we can't determine the extension, default to .jpg for common image services
    # This is especially useful for placeholder services and dynamic image URLs
    if any(service in url.lower() for service in ['placeholder', 'image', 'picsum', 'unsplash', 'pexels', 'pixabay']):
        return '.jpg'
    
    # For any other URL that might be an image, try .jpg as default
    # This is a reasonable fallback for most image URLs
    return '.jpg'

def download_file(url, storage_path="/tmp/"):
    """Download a file from URL to local storage."""
    # Check if url is actually a local file path
    if os.path.exists(url):
        # It's a local file, return the path as-is
        return url
    
    # Create storage directory if it doesn't exist
    os.makedirs(storage_path, exist_ok=True)
    
    file_id = str(uuid.uuid4())
    extension = get_extension_from_url(url)
    local_filename = os.path.join(storage_path, f"{file_id}{extension}")

    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()

        with open(local_filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return local_filename
    except Exception as e:
        if os.path.exists(local_filename):
            os.remove(local_filename)
        raise e

