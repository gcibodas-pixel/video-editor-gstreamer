"""
GStreamer Pipeline Module
Constructs and manages GStreamer pipelines for video playback and rendering
"""

import logging
from typing import Optional, Dict, Any
import gi

gi.require_version('Gst', '1.0')
from gi.repository import Gst, GObject

logger = logging.getLogger(__name__)

# Initialize GStreamer
Gst.init(None)

class GStreamerPipeline:
    """Base GStreamer pipeline handler"""
    
    def __init__(self, name: str):
        self.name = name
        self.pipeline: Optional[Gst.Pipeline] = None
        self.is_playing = False
    
    def create_pipeline(self) -> Gst.Pipeline:
        """Create basic pipeline"""
        self.pipeline = Gst.Pipeline.new(self.name)
        logger.info(f"Created GStreamer pipeline: {self.name}")
        return self.pipeline
    
    def add_element(self, element: Gst.Element) -> None:
        """Add element to pipeline"""
        if self.pipeline:
            self.pipeline.add(element)
    
    def play(self) -> None:
        """Start pipeline playback"""
        if self.pipeline:
            self.pipeline.set_state(Gst.State.PLAYING)
            self.is_playing = True
            logger.info("Pipeline started playing")
    
    def pause(self) -> None:
        """Pause pipeline playback"""
        if self.pipeline:
            self.pipeline.set_state(Gst.State.PAUSED)
            self.is_playing = False
            logger.info("Pipeline paused")
    
    def stop(self) -> None:
        """Stop pipeline playback"""
        if self.pipeline:
            self.pipeline.set_state(Gst.State.NULL)
            self.is_playing = False
            logger.info("Pipeline stopped")

class VideoPlaybackPipeline(GStreamerPipeline):
    """Pipeline for video playback with looping"""
    
    def __init__(self, video_file: str, loop_count: int = 1):
        super().__init__("video-playback")
        self.video_file = video_file
        self.loop_count = loop_count
        self.video_source = None
        self.videoscale = None
        self.videoconvert = None
        self.video_sink = None
    
    def build_pipeline(self, display_width: int = 1920, display_height: int = 1080) -> Gst.Pipeline:
        """Build video playback pipeline with looping"""
        self.create_pipeline()
        
        try:
            # Create elements
            self.video_source = Gst.ElementFactory.make("filesrc", "video-source")
            self.video_source.set_property("location", self.video_file)
            
            decodebin = Gst.ElementFactory.make("decodebin", "decoder")
            
            # Video processing elements
            videoconvert = Gst.ElementFactory.make("videoconvert", "videoconvert")
            videoscale = Gst.ElementFactory.make("videoscale", "videoscale")
            
            # Video sink (for preview)
            self.video_sink = Gst.ElementFactory.make("autovideosink", "video-sink")
            
            # Add elements to pipeline
            for element in [self.video_source, decodebin, videoconvert, videoscale, self.video_sink]:
                if element is None:
                    logger.error("Failed to create element")
                    return None
                self.pipeline.add(element)
            
            # Link elements
            self.video_source.link(decodebin)
            decodebin.connect("pad-added", self._on_pad_added, videoconvert)
            videoconvert.link(videoscale)
            videoscale.link(self.video_sink)
            
            logger.info(f"Built video playback pipeline for: {self.video_file}")
            return self.pipeline
        
        except Exception as e:
            logger.error(f"Error building pipeline: {e}")
            return None
    
    def _on_pad_added(self, decodebin, pad, videoconvert):
        """Handle pad added signal from decodebin"""
        sink_pad = videoconvert.get_static_pad("sink")
        pad.link(sink_pad)

class AudioMixingPipeline(GStreamerPipeline):
    """Pipeline for audio mixing from multiple sources"""
    
    def __init__(self):
        super().__init__("audio-mixer")
        self.audio_sources = {}
        self.mixer = None
        self.audio_sink = None
    
    def build_pipeline(self, sample_rate: int = 48000, channels: int = 2) -> Gst.Pipeline:
        """Build audio mixing pipeline"""
        self.create_pipeline()
        
        try:
            # Create mixer element
            self.mixer = Gst.ElementFactory.make("audiomixer", "mixer")
            
            # Audio sink
            self.audio_sink = Gst.ElementFactory.make("audioconvert", "audioconvert")
            audio_resample = Gst.ElementFactory.make("audioresample", "audioresample")
            auto_audio_sink = Gst.ElementFactory.make("autoaudiosink", "audio-sink")
            
            # Add elements
            for element in [self.mixer, self.audio_sink, audio_resample, auto_audio_sink]:
                if element is None:
                    logger.error("Failed to create audio element")
                    return None
                self.pipeline.add(element)
            
            # Link elements
            self.mixer.link(self.audio_sink)
            self.audio_sink.link(audio_resample)
            audio_resample.link(auto_audio_sink)
            
            logger.info("Built audio mixing pipeline")
            return self.pipeline
        
        except Exception as e:
            logger.error(f"Error building audio pipeline: {e}")
            return None
    
    def add_audio_source(self, name: str, file_path: str) -> bool:
        """Add audio source to mixer"""
        try:
            # Create file source
            filesrc = Gst.ElementFactory.make("filesrc", f"{name}-src")
            filesrc.set_property("location", file_path)
            
            # Create decoder
            decodebin = Gst.ElementFactory.make("decodebin", f"{name}-decoder")
            
            # Create volume control
            volume = Gst.ElementFactory.make("volume", f"{name}-volume")
            volume.set_property("volume", 1.0)
            
            # Add to pipeline
            for element in [filesrc, decodebin, volume]:
                self.pipeline.add(element)
            
            # Link and connect signals
            filesrc.link(decodebin)
            decodebin.connect("pad-added", self._on_audio_pad_added, volume)
            
            self.audio_sources[name] = {
                'source': filesrc,
                'volume': volume,
                'path': file_path
            }
            
            logger.info(f"Added audio source: {name} ({file_path})")
            return True
        
        except Exception as e:
            logger.error(f"Error adding audio source: {e}")
            return False
    
    def _on_audio_pad_added(self, decodebin, pad, volume):
        """Handle audio pad added signal"""
        sink_pad = volume.get_static_pad("sink")
        if not sink_pad.is_linked():
            pad.link(sink_pad)
            
            # Link volume to mixer
            mixer_pad = self.mixer.get_request_pad("sink_%u")
            volume_src_pad = volume.get_static_pad("src")
            volume_src_pad.link(mixer_pad)

class CombinedPipeline(GStreamerPipeline):
    """Combined pipeline for video + multi-audio rendering"""
    
    def __init__(self):
        super().__init__("combined-render")
        self.video_pipeline: Optional[VideoPlaybackPipeline] = None
        self.audio_pipeline: Optional[AudioMixingPipeline] = None
    
    def build_pipeline(self, video_file: str, audio_files: Dict[str, str], 
                      output_file: str, loop_count: int = 1) -> bool:
        """Build combined render pipeline"""
        try:
            # Create and build video pipeline
            self.video_pipeline = VideoPlaybackPipeline(video_file, loop_count)
            if not self.video_pipeline.build_pipeline():
                return False
            
            # Create and build audio pipeline
            self.audio_pipeline = AudioMixingPipeline()
            if not self.audio_pipeline.build_pipeline():
                return False
            
            # Add audio sources
            for name, path in audio_files.items():
                if not self.audio_pipeline.add_audio_source(name, path):
                    logger.warning(f"Failed to add audio source: {name}")
            
            logger.info("Built combined video+audio pipeline")
            return True
        
        except Exception as e:
            logger.error(f"Error building combined pipeline: {e}")
            return False
    
    def set_audio_track_volume(self, track_name: str, volume: float) -> None:
        """Set volume for specific audio track"""
        if track_name in self.audio_pipeline.audio_sources:
            vol_element = self.audio_pipeline.audio_sources[track_name]['volume']
            vol_element.set_property("volume", max(0.0, min(1.0, volume)))
            logger.info(f"Set {track_name} volume to {volume}")
    
    def get_position(self) -> float:
        """Get current playback position in seconds"""
        if self.pipeline:
            success, position = self.pipeline.query_position(Gst.Format.TIME)
            if success:
                return position / Gst.SECOND
        return 0.0
    
    def get_duration(self) -> float:
        """Get pipeline duration in seconds"""
        if self.pipeline:
            success, duration = self.pipeline.query_duration(Gst.Format.TIME)
            if success:
                return duration / Gst.SECOND
        return 0.0
