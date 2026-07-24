"""
Audio Engine Module
Handles multi-track audio mixing and processing
"""

import numpy as np
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class AudioTrack:
    """Represents a single audio track"""
    
    def __init__(self, name: str, sample_rate: int = 48000):
        self.name = name
        self.sample_rate = sample_rate
        self.audio_data = np.array([], dtype=np.float32)
        self.volume = 1.0
        self.is_muted = False
    
    def set_volume(self, volume: float) -> None:
        """Set track volume (0.0 to 1.0)"""
        self.volume = np.clip(volume, 0.0, 1.0)
    
    def load_audio(self, audio_data: np.ndarray) -> None:
        """Load audio data"""
        self.audio_data = audio_data.astype(np.float32)

class AudioEngine:
    """Main audio mixing engine"""
    
    def __init__(self, sample_rate: int = 48000):
        self.sample_rate = sample_rate
        self.tracks: Dict[str, AudioTrack] = {}
    
    def add_track(self, track_name: str) -> AudioTrack:
        """Add new audio track"""
        track = AudioTrack(track_name, self.sample_rate)
        self.tracks[track_name] = track
        logger.info(f"Added audio track: {track_name}")
        return track
    
    def mix_tracks(self) -> np.ndarray:
        """Mix all audio tracks together"""
        if not self.tracks:
            logger.warning("No audio tracks to mix")
            return np.array([], dtype=np.float32)
        
        # Find maximum length
        max_length = max(len(track.audio_data) for track in self.tracks.values())
        
        if max_length == 0:
            return np.array([], dtype=np.float32)
        
        # Initialize output
        output = np.zeros(max_length, dtype=np.float32)
        
        # Mix all tracks
        for track in self.tracks.values():
            if track.is_muted:
                continue
            
            audio = track.audio_data * track.volume
            output[:len(audio)] += audio
        
        # Normalize to prevent clipping
        max_val = np.max(np.abs(output))
        if max_val > 1.0:
            output = output / max_val
        
        logger.info(f"Mixed {len(self.tracks)} audio tracks")
        return output
