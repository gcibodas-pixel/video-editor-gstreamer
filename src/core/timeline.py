"""
Timeline Management Module
Handles video and audio track management, timing, and sequencing
"""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum

class TrackType(Enum):
    VIDEO = "video"
    AUDIO = "audio"

@dataclass
class TimelineClip:
    """Represents a single clip on the timeline"""
    id: str
    name: str
    file_path: str
    start_time: float  # in seconds
    duration: float    # in seconds
    track_type: TrackType
    volume: float = 1.0  # 0.0 to 1.0
    
    @property
    def end_time(self) -> float:
        return self.start_time + self.duration

@dataclass
class Timeline:
    """Main timeline container for video and audio tracks"""
    name: str
    fps: int = 30
    width: int = 1920
    height: int = 1080
    sample_rate: int = 48000
    
    video_clips: List[TimelineClip] = field(default_factory=list)
    audio_clips: List[TimelineClip] = field(default_factory=list)
    
    def add_video_clip(self, clip: TimelineClip) -> None:
        """Add video clip to timeline"""
        if clip.track_type != TrackType.VIDEO:
            raise ValueError("Expected video clip")
        self.video_clips.append(clip)
    
    def add_audio_clip(self, clip: TimelineClip) -> None:
        """Add audio clip to timeline"""
        if clip.track_type != TrackType.AUDIO:
            raise ValueError("Expected audio clip")
        self.audio_clips.append(clip)
    
    def get_total_duration(self) -> float:
        """Get total timeline duration"""
        all_clips = self.video_clips + self.audio_clips
        if not all_clips:
            return 0.0
        return max(clip.end_time for clip in all_clips)
    
    def remove_clip(self, clip_id: str) -> bool:
        """Remove clip by ID"""
        for clips_list in [self.video_clips, self.audio_clips]:
            for i, clip in enumerate(clips_list):
                if clip.id == clip_id:
                    clips_list.pop(i)
                    return True
        return False
