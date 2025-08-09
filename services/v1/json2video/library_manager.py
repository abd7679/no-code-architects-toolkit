# Copyright (c) 2025 Stephen G. Pope

import os
import random
import logging
from typing import List, Optional
from pathlib import Path

class LibraryManager:
    """
    Manages video library and provides random clip selection functionality
    """
    
    def __init__(self, library_path: str):
        self.library_path = Path(library_path)
        self.supported_formats = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.m4v'}
        
        if not self.library_path.exists():
            raise Exception(f"Library path does not exist: {library_path}")
    
    def get_random_clips(self, niche: str, count: int = 3, duration: Optional[int] = None) -> List[str]:
        """
        Get random video clips from a specific niche folder
        
        Args:
            niche: Name of the niche folder
            count: Number of clips to select
            duration: Target duration per clip (not implemented yet)
            
        Returns:
            List of absolute paths to selected video files
        """
        try:
            niche_path = self.library_path / niche
            
            if not niche_path.exists():
                raise Exception(f"Niche folder does not exist: {niche_path}")
            
            # Find all video files in the niche folder
            video_files = []
            for file_path in niche_path.rglob('*'):
                if file_path.is_file() and file_path.suffix.lower() in self.supported_formats:
                    video_files.append(str(file_path.absolute()))
            
            if not video_files:
                raise Exception(f"No video files found in niche: {niche}")
            
            logging.info(f"Found {len(video_files)} video files in niche '{niche}'")
            
            # Select random clips
            if len(video_files) <= count:
                # If we have fewer files than requested, return all
                selected_clips = video_files
                logging.warning(f"Only {len(video_files)} files available, returning all")
            else:
                # Randomly select the requested number of clips
                selected_clips = random.sample(video_files, count)
            
            logging.info(f"Selected {len(selected_clips)} clips from niche '{niche}'")
            return selected_clips
            
        except Exception as e:
            logging.error(f"Error selecting clips from niche '{niche}': {str(e)}")
            raise
    
    def list_niches(self) -> List[str]:
        """
        List all available niche folders
        
        Returns:
            List of niche folder names
        """
        try:
            niches = []
            for item in self.library_path.iterdir():
                if item.is_dir():
                    niches.append(item.name)
            return sorted(niches)
        except Exception as e:
            logging.error(f"Error listing niches: {str(e)}")
            return []
    
    def get_niche_info(self, niche: str) -> dict:
        """
        Get information about a specific niche
        
        Args:
            niche: Name of the niche folder
            
        Returns:
            Dictionary with niche information
        """
        try:
            niche_path = self.library_path / niche
            
            if not niche_path.exists():
                return {'error': f'Niche does not exist: {niche}'}
            
            video_files = []
            for file_path in niche_path.rglob('*'):
                if file_path.is_file() and file_path.suffix.lower() in self.supported_formats:
                    video_files.append({
                        'name': file_path.name,
                        'path': str(file_path.absolute()),
                        'size': file_path.stat().st_size
                    })
            
            return {
                'niche': niche,
                'path': str(niche_path.absolute()),
                'video_count': len(video_files),
                'videos': video_files
            }
            
        except Exception as e:
            logging.error(f"Error getting niche info for '{niche}': {str(e)}")
            return {'error': str(e)}
    
    def validate_library_structure(self) -> dict:
        """
        Validate the library structure and return a report
        
        Returns:
            Dictionary with validation results
        """
        try:
            report = {
                'library_path': str(self.library_path.absolute()),
                'exists': self.library_path.exists(),
                'niches': [],
                'total_videos': 0,
                'errors': []
            }
            
            if not self.library_path.exists():
                report['errors'].append('Library path does not exist')
                return report
            
            for item in self.library_path.iterdir():
                if item.is_dir():
                    niche_info = self.get_niche_info(item.name)
                    if 'error' not in niche_info:
                        report['niches'].append(niche_info)
                        report['total_videos'] += niche_info['video_count']
                    else:
                        report['errors'].append(f"Error in niche '{item.name}': {niche_info['error']}")
            
            return report
            
        except Exception as e:
            logging.error(f"Error validating library structure: {str(e)}")
            return {'error': str(e)}