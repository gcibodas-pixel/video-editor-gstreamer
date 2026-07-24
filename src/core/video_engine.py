"""
Video Engine Module
Handles video processing and looping
"""

import logging
from typing import Optional
import numpy as np

logger = logging.getLogger(__name__)

class VideoLooper:
    """Handles video looping logic"""
    
    def __init__(self, video_duration: float):
        self.video_duration = video_duration
        self.loop_count = 1
    
    def calculate_loops(self, target_duration: float) -> int:
        """Calculate how many times to loop video to match target duration"""
        if self.video_duration <= 0:
            raise ValueError("Video duration must be positive")
        
        self.loop_count = int(np.ceil(target_duration / self.video_duration))
        logger.info(f"Video will loop {self.loop_count}x to match {target_duration}s")
        return self.loop_count
    
    def get_total_duration(self) -> float:
        """Get total duration after looping"""
        return self.video_duration * self.loop_count

class VideoEngine:
    """Main video processing engine"""
    
    def __init__(self):
        self.video_file = None
        self.video_looper: Optional[VideoLooper] = None
        self.width = 1920
        self.height = 1080
        self.fps = 30
    
    def load_video(self, file_path: str) -> None:
        """Load video file"""
        logger.info(f"Loading video: {file_path}")
        self.video_file = file_path
    
    def set_output_specs(self, width: int, height: int, fps: int) -> None:
        """Set output specifications"""
        self.width = width
        self.height = height
        self.fps = fps
        logger.info(f"Output specs: {width}x{height} @ {fps}fps")
