"""
Video Monitor Widget
Real-time video preview and playback monitor
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSlider, QSpinBox
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QSize
from PyQt6.QtGui import QPainter, QColor, QImage, QFont, QPen
from PyQt6.QtCore import QRect

logger = logging.getLogger(__name__)

class MonitorDisplay(QWidget):
    """Video display area"""
    
    ASPECT_RATIO = 16 / 9
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_frame = None
        self.playback_position = 0.0
        self.total_duration = 0.0
        self.frame_count = 0
        self.is_playing = False
        
        self.setMinimumSize(640, 360)
        self.setStyleSheet("background-color: #000000;")
    
    def set_frame(self, frame_data) -> None:
        """Set frame data to display"""
        if isinstance(frame_data, QImage):
            self.current_frame = frame_data
            self.update()
    
    def set_playback_info(self, position: float, duration: float, frame: int) -> None:
        """Update playback information"""
        self.playback_position = position
        self.total_duration = duration
        self.frame_count = frame
        self.update()
    
    def paintEvent(self, event):
        """Paint video frame or placeholder"""
        painter = QPainter(self)
        
        # Draw background
        painter.fillRect(self.rect(), QColor(0, 0, 0))
        
        # Draw frame if available
        if self.current_frame:
            painter.drawImage(0, 0, self.current_frame)
        else:
            # Draw placeholder
            painter.fillRect(self.rect(), QColor(30, 30, 30))
            
            painter.setPen(Qt.PenStyle.SolidLine)
            painter.drawRect(0, 0, self.width() - 1, self.height() - 1)
            
            text_pen = QPen(QColor(150, 150, 150))
            painter.setPen(text_pen)
            font = QFont()
            font.setPointSize(14)
            painter.setFont(font)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, 
                           "No video loaded\nLoad a video to preview")
        
        # Draw playback info overlay
        if self.total_duration > 0:
            overlay_pen = QPen(QColor(0, 255, 0))
            painter.setPen(overlay_pen)
            font = QFont()
            font.setPointSize(10)
            font.setBold(True)
            painter.setFont(font)
            
            # Frame info
            frame_text = f"Frame: {self.frame_count}"
            painter.drawText(10, 25, frame_text)
            
            # Time info
            pos_min, pos_sec = divmod(self.playback_position, 60)
            dur_min, dur_sec = divmod(self.total_duration, 60)
            time_text = f"{int(pos_min):02d}:{int(pos_sec):02d} / {int(dur_min):02d}:{int(dur_sec):02d}"
            painter.drawText(10, 45, time_text)
            
            # Playback state
            state_text = "▶ PLAYING" if self.is_playing else "⏸ PAUSED"
            painter.drawText(10, self.height() - 15, state_text)

class MonitorWidget(QWidget):
    """Complete video monitor widget with controls"""
    
    playback_position_changed = pyqtSignal(float)  # position in seconds
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.display: Optional[MonitorDisplay] = None
        self.is_playing = False
        self.playback_timer = QTimer()
        self.playback_timer.timeout.connect(self._on_timer_tick)
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize monitor UI"""
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # Video display area
        self.display = MonitorDisplay()
        main_layout.addWidget(self.display)
        
        # Playback controls
        controls_layout = QHBoxLayout()
        
        # Play/Pause button
        self.play_btn = QPushButton("▶ Play")
        self.play_btn.clicked.connect(self.toggle_playback)
        controls_layout.addWidget(self.play_btn)
        
        # Stop button
        stop_btn = QPushButton("⏹ Stop")
        stop_btn.clicked.connect(self.stop_playback)
        controls_layout.addWidget(stop_btn)
        
        controls_layout.addSpacing(20)
        
        # Time display
        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setMinimumWidth(120)
        controls_layout.addWidget(self.time_label)
        
        controls_layout.addSpacing(20)
        
        # Playback speed
        speed_label = QLabel("Speed:")
        controls_layout.addWidget(speed_label)
        
        self.speed_spin = QSpinBox()
        self.speed_spin.setMinimum(25)
        self.speed_spin.setMaximum(200)
        self.speed_spin.setValue(100)
        self.speed_spin.setSuffix("%")
        self.speed_spin.setMaximumWidth(80)
        controls_layout.addWidget(self.speed_spin)
        
        controls_layout.addStretch()
        
        main_layout.addLayout(controls_layout)
        
        # Seek bar
        seek_layout = QHBoxLayout()
        
        self.seek_slider = QSlider(Qt.Orientation.Horizontal)
        self.seek_slider.setMinimum(0)
        self.seek_slider.setMaximum(100)
        self.seek_slider.sliderMoved.connect(self._on_seek)
        seek_layout.addWidget(self.seek_slider)
        
        self.frame_spin = QSpinBox()
        self.frame_spin.setMinimumWidth(80)
        self.frame_spin.setMaximumWidth(100)
        seek_layout.addWidget(self.frame_spin)
        
        main_layout.addLayout(seek_layout)
    
    def play(self) -> None:
        """Start playback"""
        self.is_playing = True
        self.play_btn.setText("⏸ Pause")
        self.display.is_playing = True
        self.playback_timer.start(16)  # ~60fps
        logger.info("Monitor playback started")
    
    def pause(self) -> None:
        """Pause playback"""
        self.is_playing = False
        self.play_btn.setText("▶ Play")
        self.display.is_playing = False
        self.playback_timer.stop()
        logger.info("Monitor playback paused")
    
    def stop_playback(self) -> None:
        """Stop playback"""
        self.pause()
        self.seek_slider.setValue(0)
        logger.info("Monitor playback stopped")
    
    def toggle_playback(self) -> None:
        """Toggle between play and pause"""
        if self.is_playing:
            self.pause()
        else:
            self.play()
    
    def set_duration(self, duration: float) -> None:
        """Set total duration"""
        self.display.total_duration = duration
        self.seek_slider.setMaximum(int(duration * 1000))
        self.frame_spin.setMaximum(int(duration * 30))  # Assume 30fps
        self._update_time_display()
    
    def set_playback_position(self, position: float) -> None:
        """Set playback position in seconds"""
        self.display.playback_position = position
        self.seek_slider.setValue(int(position * 1000))
        self.frame_spin.setValue(int(position * 30))
        self._update_time_display()
        self.playback_position_changed.emit(position)
    
    def _update_time_display(self) -> None:
        """Update time display label"""
        pos = self.display.playback_position
        dur = self.display.total_duration
        
        pos_min, pos_sec = divmod(int(pos), 60)
        dur_min, dur_sec = divmod(int(dur), 60)
        
        self.time_label.setText(f"{pos_min:02d}:{pos_sec:02d} / {dur_min:02d}:{dur_sec:02d}")
    
    def _on_seek(self, value: int) -> None:
        """Handle seek bar movement"""
        position = value / 1000.0
        self.set_playback_position(position)
    
    def _on_timer_tick(self) -> None:
        """Handle playback timer tick"""
        if self.is_playing:
            speed = self.speed_spin.value() / 100.0
            new_position = self.display.playback_position + (0.016 * speed)
            
            if new_position >= self.display.total_duration:
                self.stop_playback()
            else:
                self.set_playback_position(new_position)
    
    def load_video(self, file_path: str) -> None:
        """Load video file for preview"""
        logger.info(f"Loading video for preview: {file_path}")
        # This would integrate with GStreamer player
        self.set_duration(120.0)  # Placeholder
