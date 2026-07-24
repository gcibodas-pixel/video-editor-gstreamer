"""
Timeline Widget
Visual timeline editor component for managing video and audio tracks
"""

import logging
from typing import Optional, List, Callable
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
    QLabel, QPushButton, QSlider, QSpinBox, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QPoint
from PyQt6.QtGui import QPainter, QColor, QFont, QPen, QBrush, QRect
from PyQt6.QtCore import QRect as QRectF

logger = logging.getLogger(__name__)

class TimelineTrack(QWidget):
    """Represents a single track in timeline"""
    
    TRACK_HEIGHT = 60
    CLIP_MIN_WIDTH = 10
    
    clip_selected = pyqtSignal(str)  # clip_id
    clip_moved = pyqtSignal(str, float)  # clip_id, new_time
    
    def __init__(self, track_name: str, track_type: str, parent=None):
        super().__init__(parent)
        self.track_name = track_name
        self.track_type = track_type  # "video" or "audio"
        self.clips = {}  # {clip_id: clip_data}
        self.selected_clip = None
        
        self.setFixedHeight(self.TRACK_HEIGHT)
        self.setMinimumWidth(800)
        
        # Dragging state
        self.dragging = False
        self.drag_start_pos = None
        self.drag_clip_id = None
    
    def add_clip(self, clip_id: str, name: str, start_time: float, duration: float) -> None:
        """Add clip to track"""
        self.clips[clip_id] = {
            'name': name,
            'start_time': start_time,
            'duration': duration,
            'selected': False
        }
        logger.info(f"Added clip {clip_id} to track {self.track_name}")
        self.update()
    
    def remove_clip(self, clip_id: str) -> None:
        """Remove clip from track"""
        if clip_id in self.clips:
            del self.clips[clip_id]
            self.update()
    
    def select_clip(self, clip_id: str) -> None:
        """Select clip"""
        if self.selected_clip:
            self.clips[self.selected_clip]['selected'] = False
        
        if clip_id in self.clips:
            self.clips[clip_id]['selected'] = True
            self.selected_clip = clip_id
            self.clip_selected.emit(clip_id)
        
        self.update()
    
    def paintEvent(self, event):
        """Paint track and clips"""
        painter = QPainter(self)
        
        # Draw track background
        bg_color = QColor(45, 45, 50) if self.track_type == "video" else QColor(40, 50, 45)
        painter.fillRect(self.rect(), bg_color)
        
        # Draw track border
        border_pen = QPen(QColor(100, 100, 100))
        painter.setPen(border_pen)
        painter.drawRect(0, 0, self.width() - 1, self.height() - 1)
        
        # Draw clips
        pixels_per_second = self.width() / 120  # Assume 120s max
        
        for clip_id, clip_data in self.clips.items():
            x = int(clip_data['start_time'] * pixels_per_second)
            w = int(clip_data['duration'] * pixels_per_second)
            w = max(w, self.CLIP_MIN_WIDTH)
            
            # Draw clip rectangle
            clip_color = QColor(100, 150, 200) if not clip_data['selected'] else QColor(200, 100, 100)
            painter.fillRect(x, 5, w, self.height() - 10, clip_color)
            
            # Draw clip border
            if clip_data['selected']:
                border_pen = QPen(QColor(255, 200, 0), 2)
            else:
                border_pen = QPen(QColor(80, 120, 150))
            
            painter.setPen(border_pen)
            painter.drawRect(x, 5, w, self.height() - 10)
            
            # Draw clip name
            text_pen = QPen(QColor(255, 255, 255))
            painter.setPen(text_pen)
            font = QFont()
            font.setPointSize(8)
            painter.setFont(font)
            painter.drawText(x + 5, 15, w - 10, self.height() - 20, Qt.TextFlag.AlignVCenter, clip_data['name'])
    
    def mousePressEvent(self, event):
        """Handle mouse press"""
        if event.button() == Qt.MouseButton.LeftButton:
            pixels_per_second = self.width() / 120
            
            for clip_id, clip_data in self.clips.items():
                x = int(clip_data['start_time'] * pixels_per_second)
                w = int(clip_data['duration'] * pixels_per_second)
                
                if x <= event.pos().x() <= x + w:
                    self.select_clip(clip_id)
                    self.dragging = True
                    self.drag_start_pos = event.pos()
                    self.drag_clip_id = clip_id
                    break
    
    def mouseMoveEvent(self, event):
        """Handle mouse move"""
        if self.dragging and self.drag_clip_id:
            delta = event.pos().x() - self.drag_start_pos.x()
            pixels_per_second = self.width() / 120
            delta_time = delta / pixels_per_second
            
            new_time = max(0, self.clips[self.drag_clip_id]['start_time'] + delta_time)
            self.clips[self.drag_clip_id]['start_time'] = new_time
            
            self.clip_moved.emit(self.drag_clip_id, new_time)
            self.update()
    
    def mouseReleaseEvent(self, event):
        """Handle mouse release"""
        self.dragging = False
        self.drag_start_pos = None

class TimelineWidget(QWidget):
    """Main timeline widget"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.tracks: List[TimelineTrack] = []
        self.playback_position = 0.0
        self.total_duration = 120.0  # seconds
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize timeline UI"""
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # Top controls
        controls_layout = QHBoxLayout()
        
        play_btn = QPushButton("▶ Play")
        play_btn.clicked.connect(self.on_play)
        controls_layout.addWidget(play_btn)
        
        pause_btn = QPushButton("⏸ Pause")
        pause_btn.clicked.connect(self.on_pause)
        controls_layout.addWidget(pause_btn)
        
        stop_btn = QPushButton("⏹ Stop")
        stop_btn.clicked.connect(self.on_stop)
        controls_layout.addWidget(stop_btn)
        
        controls_layout.addStretch()
        
        zoom_label = QLabel("Zoom:")
        controls_layout.addWidget(zoom_label)
        
        zoom_slider = QSlider(Qt.Orientation.Horizontal)
        zoom_slider.setMinimum(1)
        zoom_slider.setMaximum(10)
        zoom_slider.setValue(5)
        zoom_slider.setMaximumWidth(150)
        controls_layout.addWidget(zoom_slider)
        
        main_layout.addLayout(controls_layout)
        
        # Timeline area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        
        timeline_content = QWidget()
        timeline_layout = QVBoxLayout()
        timeline_content.setLayout(timeline_layout)
        
        # Add sample tracks
        for i in range(3):
            track = TimelineTrack(f"Track {i+1}", "audio" if i > 0 else "video")
            self.tracks.append(track)
            timeline_layout.addWidget(track)
        
        timeline_layout.addStretch()
        scroll_area.setWidget(timeline_content)
        main_layout.addWidget(scroll_area)
        
        # Bottom info
        info_layout = QHBoxLayout()
        
        position_label = QLabel("Position: 0.0s")
        info_layout.addWidget(position_label)
        
        duration_label = QLabel(f"Duration: {self.total_duration}s")
        info_layout.addWidget(duration_label)
        
        info_layout.addStretch()
        
        fps_label = QLabel("FPS:")
        info_layout.addWidget(fps_label)
        
        fps_spin = QSpinBox()
        fps_spin.setValue(30)
        fps_spin.setMaximumWidth(60)
        info_layout.addWidget(fps_spin)
        
        main_layout.addLayout(info_layout)
    
    def add_track(self, track_name: str, track_type: str) -> TimelineTrack:
        """Add new track to timeline"""
        track = TimelineTrack(track_name, track_type)
        self.tracks.append(track)
        logger.info(f"Added {track_type} track: {track_name}")
        return track
    
    def on_play(self):
        """Play timeline"""
        logger.info("Timeline play pressed")
    
    def on_pause(self):
        """Pause timeline"""
        logger.info("Timeline pause pressed")
    
    def on_stop(self):
        """Stop timeline"""
        logger.info("Timeline stop pressed")
