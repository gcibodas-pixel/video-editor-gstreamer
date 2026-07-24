"""
GStreamer Playback Player
Handles playback control and monitoring
"""

import logging
from typing import Optional, Callable
import threading
import time

import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib

logger = logging.getLogger(__name__)

class PlaybackState:
    """Playback state enumeration"""
    STOPPED = "stopped"
    PLAYING = "playing"
    PAUSED = "paused"
    EOS = "end-of-stream"

class GStreamerPlayer:
    """GStreamer-based media player with monitoring"""
    
    def __init__(self, pipeline: Gst.Pipeline):
        self.pipeline = pipeline
        self.state = PlaybackState.STOPPED
        self.position = 0.0
        self.duration = 0.0
        self.is_looping = False
        
        # Callbacks
        self.on_position_changed: Optional[Callable] = None
        self.on_duration_changed: Optional[Callable] = None
        self.on_state_changed: Optional[Callable] = None
        self.on_eos: Optional[Callable] = None
        
        # Monitoring thread
        self.monitor_thread: Optional[threading.Thread] = None
        self.should_monitor = False
        
        # Setup bus for messages
        self.bus = self.pipeline.get_bus()
        self.bus.add_signal_watch()
        self.bus.connect("message", self._on_bus_message)
    
    def play(self) -> None:
        """Start playback"""
        if self.pipeline:
            self.pipeline.set_state(Gst.State.PLAYING)
            self.state = PlaybackState.PLAYING
            
            # Start monitoring
            if not self.should_monitor:
                self.should_monitor = True
                self.monitor_thread = threading.Thread(target=self._monitor_playback, daemon=True)
                self.monitor_thread.start()
            
            logger.info("Playback started")
            if self.on_state_changed:
                self.on_state_changed(self.state)
    
    def pause(self) -> None:
        """Pause playback"""
        if self.pipeline:
            self.pipeline.set_state(Gst.State.PAUSED)
            self.state = PlaybackState.PAUSED
            
            logger.info("Playback paused")
            if self.on_state_changed:
                self.on_state_changed(self.state)
    
    def stop(self) -> None:
        """Stop playback"""
        if self.pipeline:
            self.pipeline.set_state(Gst.State.NULL)
            self.state = PlaybackState.STOPPED
            self.should_monitor = False
            
            logger.info("Playback stopped")
            if self.on_state_changed:
                self.on_state_changed(self.state)
    
    def seek(self, position: float) -> None:
        """Seek to position in seconds"""
        if self.pipeline:
            time_ns = int(position * Gst.SECOND)
            event = Gst.Event.new_seek(
                1.0, Gst.Format.TIME,
                Gst.SeekFlags.FLUSH,
                Gst.SeekType.SET, time_ns,
                Gst.SeekType.NONE, 0
            )
            self.pipeline.send_event(event)
            logger.info(f"Seeked to {position}s")
    
    def set_rate(self, rate: float) -> None:
        """Set playback rate (1.0 = normal, 2.0 = 2x, 0.5 = half speed)"""
        if self.pipeline and rate > 0:
            event = Gst.Event.new_seek(
                rate, Gst.Format.TIME,
                Gst.SeekFlags.FLUSH,
                Gst.SeekType.CUR, 0,
                Gst.SeekType.NONE, 0
            )
            self.pipeline.send_event(event)
            logger.info(f"Set playback rate to {rate}x")
    
    def get_position(self) -> float:
        """Get current position in seconds"""
        if self.pipeline:
            success, position = self.pipeline.query_position(Gst.Format.TIME)
            if success:
                self.position = position / Gst.SECOND
        return self.position
    
    def get_duration(self) -> float:
        """Get total duration in seconds"""
        if self.pipeline:
            success, duration = self.pipeline.query_duration(Gst.Format.TIME)
            if success:
                self.duration = duration / Gst.SECOND
        return self.duration
    
    def _monitor_playback(self) -> None:
        """Monitor playback position and duration"""
        while self.should_monitor:
            try:
                # Query position
                pos = self.get_position()
                if pos != self.position and self.on_position_changed:
                    self.on_position_changed(pos)
                
                # Query duration
                dur = self.get_duration()
                if dur != self.duration and self.on_duration_changed:
                    self.on_duration_changed(dur)
                
                time.sleep(0.1)  # Update every 100ms
            
            except Exception as e:
                logger.error(f"Error in playback monitor: {e}")
                break
    
    def _on_bus_message(self, bus: Gst.Bus, message: Gst.Message) -> None:
        """Handle GStreamer bus messages"""
        msg_type = message.type
        
        if msg_type == Gst.MessageType.EOS:
            logger.info("End of stream reached")
            self.state = PlaybackState.EOS
            
            if self.is_looping:
                self.seek(0.0)
                self.play()
            else:
                self.stop()
            
            if self.on_eos:
                self.on_eos()
        
        elif msg_type == Gst.MessageType.ERROR:
            err, debug = message.parse_error()
            logger.error(f"GStreamer error: {err.message}")
            logger.debug(f"Debug: {debug}")
        
        elif msg_type == Gst.MessageType.WARNING:
            warn, debug = message.parse_warning()
            logger.warning(f"GStreamer warning: {warn.message}")
        
        elif msg_type == Gst.MessageType.STATE_CHANGED:
            old_state, new_state, pending = message.parse_state_changed()
            logger.debug(f"Pipeline state: {old_state} -> {new_state}")

class VideoPlayerWidget:
    """Wrapper for video playback in UI"""
    
    def __init__(self, pipeline: Gst.Pipeline):
        self.player = GStreamerPlayer(pipeline)
        self.fps = 30
        self.duration = 0.0
        self.position = 0.0
    
    def set_on_position_changed(self, callback: Callable) -> None:
        """Set position changed callback"""
        self.player.on_position_changed = callback
    
    def set_on_duration_changed(self, callback: Callable) -> None:
        """Set duration changed callback"""
        self.player.on_duration_changed = callback
    
    def set_on_state_changed(self, callback: Callable) -> None:
        """Set state changed callback"""
        self.player.on_state_changed = callback
    
    def set_on_eos(self, callback: Callable) -> None:
        """Set end-of-stream callback"""
        self.player.on_eos = callback
    
    def play(self) -> None:
        """Start playback"""
        self.player.play()
    
    def pause(self) -> None:
        """Pause playback"""
        self.player.pause()
    
    def stop(self) -> None:
        """Stop playback"""
        self.player.stop()
    
    def seek(self, position: float) -> None:
        """Seek to position"""
        self.player.seek(position)
    
    def get_current_frame(self) -> int:
        """Get current frame number"""
        position = self.player.get_position()
        return int(position * self.fps)
    
    def get_total_frames(self) -> int:
        """Get total number of frames"""
        duration = self.player.get_duration()
        return int(duration * self.fps)
