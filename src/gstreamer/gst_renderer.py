"""
GStreamer Renderer
Handles video rendering and export
"""

import logging
import os
from typing import Optional, Dict, Any
from enum import Enum

import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib

logger = logging.getLogger(__name__)

class VideoFormat(Enum):
    """Video output formats"""
    MP4 = "mp4"
    WEBM = "webm"
    MKV = "mkv"
    MOV = "mov"

class VideoCodec(Enum):
    """Video codecs"""
    H264 = "h264"
    H265 = "h265"
    VP8 = "vp8"
    VP9 = "vp9"

class AudioCodec(Enum):
    """Audio codecs"""
    AAC = "aac"
    MP3 = "mp3"
    OPUS = "opus"
    VORBIS = "vorbis"

class GStreamerRenderer:
    """Handles video rendering and export"""
    
    def __init__(self):
        self.pipeline: Optional[Gst.Pipeline] = None
        self.output_file = None
        self.is_rendering = False
        self.render_progress = 0.0
    
    def build_render_pipeline(self, 
                            video_file: str,
                            audio_files: Dict[str, str],
                            output_file: str,
                            video_codec: VideoCodec = VideoCodec.H264,
                            audio_codec: AudioCodec = AudioCodec.AAC,
                            bitrate_video: int = 5000,
                            bitrate_audio: int = 128,
                            loop_count: int = 1) -> bool:
        """
        Build rendering pipeline
        
        Args:
            video_file: Input video file path
            audio_files: Dict of audio file paths {name: path}
            output_file: Output file path
            video_codec: Video codec to use
            audio_codec: Audio codec to use
            bitrate_video: Video bitrate in kbps
            bitrate_audio: Audio bitrate in kbps
            loop_count: Number of times to loop video
        """
        try:
            self.pipeline = Gst.Pipeline.new("render-pipeline")
            self.output_file = output_file
            
            # Create video elements
            video_source = self._create_video_source(video_file, loop_count)
            if not video_source:
                return False
            
            # Create audio elements
            audio_mixer = self._create_audio_mixer(audio_files)
            if not audio_mixer:
                return False
            
            # Create encoding elements
            video_encoder = self._create_video_encoder(video_codec, bitrate_video)
            audio_encoder = self._create_audio_encoder(audio_codec, bitrate_audio)
            muxer = self._create_muxer(output_file)
            
            # Add all elements to pipeline
            elements = [video_source, audio_mixer, video_encoder, audio_encoder, muxer]
            for element in elements:
                if element:
                    self.pipeline.add(element)
            
            # Link elements
            # Video path: filesrc -> decodebin -> videoconvert -> videoscale -> video_encoder
            # Audio path: audio_mixer -> audioconvert -> audio_encoder
            # Muxer: video_encoder + audio_encoder -> muxer -> filesink
            
            logger.info("Render pipeline built successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error building render pipeline: {e}")
            return False
    
    def _create_video_source(self, video_file: str, loop_count: int) -> Optional[Gst.Element]:
        """Create video source with looping"""
        try:
            filesrc = Gst.ElementFactory.make("filesrc", "video-src")
            filesrc.set_property("location", video_file)
            
            decodebin = Gst.ElementFactory.make("decodebin", "video-decoder")
            videoconvert = Gst.ElementFactory.make("videoconvert", "videoconvert")
            videoscale = Gst.ElementFactory.make("videoscale", "videoscale")
            
            # Create loop element using identity with repeat
            identity = Gst.ElementFactory.make("identity", "video-loop")
            
            elements = [filesrc, decodebin, videoconvert, videoscale, identity]
            for elem in elements:
                if elem is None:
                    logger.error("Failed to create video element")
                    return None
                self.pipeline.add(elem)
            
            filesrc.link(decodebin)
            decodebin.connect("pad-added", self._on_video_pad_added, videoconvert)
            videoconvert.link(videoscale)
            videoscale.link(identity)
            
            return identity
        
        except Exception as e:
            logger.error(f"Error creating video source: {e}")
            return None
    
    def _create_audio_mixer(self, audio_files: Dict[str, str]) -> Optional[Gst.Element]:
        """Create audio mixer from multiple sources"""
        try:
            mixer = Gst.ElementFactory.make("audiomixer", "mixer")
            
            self.pipeline.add(mixer)
            
            # Add audio sources
            for name, path in audio_files.items():
                self._add_audio_source_to_mixer(path, mixer, name)
            
            return mixer
        
        except Exception as e:
            logger.error(f"Error creating audio mixer: {e}")
            return None
    
    def _add_audio_source_to_mixer(self, audio_file: str, mixer: Gst.Element, name: str) -> None:
        """Add audio source to mixer"""
        try:
            filesrc = Gst.ElementFactory.make("filesrc", f"{name}-src")
            filesrc.set_property("location", audio_file)
            
            decodebin = Gst.ElementFactory.make("decodebin", f"{name}-decoder")
            volume = Gst.ElementFactory.make("volume", f"{name}-volume")
            
            for elem in [filesrc, decodebin, volume]:
                self.pipeline.add(elem)
            
            filesrc.link(decodebin)
            decodebin.connect("pad-added", self._on_audio_pad_added, volume)
            
            # Link volume to mixer
            volume_src = volume.get_static_pad("src")
            mixer_sink = mixer.get_request_pad("sink_%u")
            volume_src.link(mixer_sink)
        
        except Exception as e:
            logger.error(f"Error adding audio source: {e}")
    
    def _create_video_encoder(self, codec: VideoCodec, bitrate: int) -> Optional[Gst.Element]:
        """Create video encoder"""
        try:
            if codec == VideoCodec.H264:
                encoder = Gst.ElementFactory.make("x264enc", "video-encoder")
                encoder.set_property("bitrate", bitrate)
            elif codec == VideoCodec.H265:
                encoder = Gst.ElementFactory.make("x265enc", "video-encoder")
                encoder.set_property("bitrate", bitrate)
            elif codec == VideoCodec.VP9:
                encoder = Gst.ElementFactory.make("vp9enc", "video-encoder")
                encoder.set_property("target-bitrate", bitrate * 1000)
            else:
                encoder = Gst.ElementFactory.make("vp8enc", "video-encoder")
                encoder.set_property("target-bitrate", bitrate * 1000)
            
            self.pipeline.add(encoder)
            return encoder
        
        except Exception as e:
            logger.error(f"Error creating video encoder: {e}")
            return None
    
    def _create_audio_encoder(self, codec: AudioCodec, bitrate: int) -> Optional[Gst.Element]:
        """Create audio encoder"""
        try:
            audioconvert = Gst.ElementFactory.make("audioconvert", "audioconvert")
            
            if codec == AudioCodec.AAC:
                encoder = Gst.ElementFactory.make("faac", "audio-encoder")
            elif codec == AudioCodec.MP3:
                encoder = Gst.ElementFactory.make("lamemp3enc", "audio-encoder")
            elif codec == AudioCodec.OPUS:
                encoder = Gst.ElementFactory.make("opusenc", "audio-encoder")
            else:
                encoder = Gst.ElementFactory.make("vorbisenc", "audio-encoder")
            
            encoder.set_property("bitrate", bitrate * 1000)
            
            for elem in [audioconvert, encoder]:
                self.pipeline.add(elem)
            
            audioconvert.link(encoder)
            return audioconvert
        
        except Exception as e:
            logger.error(f"Error creating audio encoder: {e}")
            return None
    
    def _create_muxer(self, output_file: str) -> Optional[Gst.Element]:
        """Create muxer based on output file format"""
        try:
            # Determine muxer based on file extension
            ext = os.path.splitext(output_file)[1].lower()
            
            if ext == ".mp4":
                muxer = Gst.ElementFactory.make("mp4mux", "muxer")
            elif ext == ".webm":
                muxer = Gst.ElementFactory.make("webmmux", "muxer")
            elif ext == ".mkv":
                muxer = Gst.ElementFactory.make("matroskamux", "muxer")
            elif ext == ".mov":
                muxer = Gst.ElementFactory.make("qtmux", "muxer")
            else:
                logger.warning(f"Unknown format {ext}, using mp4mux")
                muxer = Gst.ElementFactory.make("mp4mux", "muxer")
            
            filesink = Gst.ElementFactory.make("filesink", "filesink")
            filesink.set_property("location", output_file)
            
            for elem in [muxer, filesink]:
                self.pipeline.add(elem)
            
            muxer.link(filesink)
            return muxer
        
        except Exception as e:
            logger.error(f"Error creating muxer: {e}")
            return None
    
    def _on_video_pad_added(self, element, pad, next_element):
        """Handle video pad added"""
        if element.name.startswith("video-decoder"):
            sink_pad = next_element.get_static_pad("sink")
            if not sink_pad.is_linked():
                pad.link(sink_pad)
    
    def _on_audio_pad_added(self, element, pad, next_element):
        """Handle audio pad added"""
        sink_pad = next_element.get_static_pad("sink")
        if not sink_pad.is_linked():
            pad.link(sink_pad)
    
    def start_rendering(self) -> bool:
        """Start rendering"""
        if not self.pipeline:
            logger.error("Pipeline not built")
            return False
        
        try:
            self.pipeline.set_state(Gst.State.PLAYING)
            self.is_rendering = True
            logger.info(f"Started rendering to {self.output_file}")
            return True
        
        except Exception as e:
            logger.error(f"Error starting rendering: {e}")
            return False
    
    def stop_rendering(self) -> None:
        """Stop rendering"""
        if self.pipeline:
            self.pipeline.set_state(Gst.State.NULL)
            self.is_rendering = False
            logger.info("Rendering stopped")
    
    def get_render_progress(self) -> float:
        """Get rendering progress (0.0 to 1.0)"""
        if self.pipeline:
            success, position = self.pipeline.query_position(Gst.Format.TIME)
            success_dur, duration = self.pipeline.query_duration(Gst.Format.TIME)
            
            if success and success_dur and duration > 0:
                self.render_progress = float(position) / float(duration)
        
        return self.render_progress
