"""
Audio Mixer Panel
Audio track mixing and level control
"""

import logging
from typing import Dict, Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider,
    QSpinBox, QDoubleSpinBox, QPushButton, QCheckBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPalette

logger = logging.getLogger(__name__)

class AudioChannelStrip(QFrame):
    """Single audio channel/track strip"""
    
    volume_changed = pyqtSignal(str, float)  # track_name, volume
    mute_toggled = pyqtSignal(str, bool)     # track_name, is_muted
    solo_toggled = pyqtSignal(str, bool)     # track_name, is_solo
    
    def __init__(self, track_name: str, track_type: str = "audio", parent=None):
        super().__init__(parent)
        self.track_name = track_name
        self.track_type = track_type
        self.volume = 1.0
        self.is_muted = False
        self.is_solo = False
        
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        self.setLineWidth(1)
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize channel strip UI"""
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # Track name
        name_label = QLabel(self.track_name)
        name_label.setStyleSheet("font-weight: bold; font-size: 10pt;")
        main_layout.addWidget(name_label)
        
        # Volume slider (vertical)
        slider_layout = QHBoxLayout()
        
        self.volume_slider = QSlider(Qt.Orientation.Vertical)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(100)
        self.volume_slider.setMinimumHeight(150)
        self.volume_slider.sliderMoved.connect(self._on_volume_changed)
        self.volume_slider.setStyleSheet("""
            QSlider::groove:vertical {
                background-color: #3a3a3a;
                width: 6px;
                margin: 2px;
                border-radius: 3px;
            }
            QSlider::handle:vertical {
                background-color: #0d47a1;
                height: 12px;
                margin: -3px;
                border-radius: 6px;
            }
            QSlider::handle:vertical:hover {
                background-color: #1565c0;
            }
        """)
        slider_layout.addWidget(self.volume_slider)
        
        # Volume display
        self.volume_label = QLabel("0 dB")
        self.volume_label.setMaximumWidth(40)
        self.volume_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        slider_layout.addWidget(self.volume_label)
        
        main_layout.addLayout(slider_layout)
        
        # Mute/Solo buttons
        buttons_layout = QHBoxLayout()
        
        self.mute_btn = QPushButton("M")
        self.mute_btn.setMaximumWidth(30)
        self.mute_btn.setCheckable(True)
        self.mute_btn.toggled.connect(self._on_mute_toggled)
        self.mute_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                padding: 4px;
            }
            QPushButton:checked {
                background-color: #c62828;
            }
        """)
        buttons_layout.addWidget(self.mute_btn)
        
        self.solo_btn = QPushButton("S")
        self.solo_btn.setMaximumWidth(30)
        self.solo_btn.setCheckable(True)
        self.solo_btn.toggled.connect(self._on_solo_toggled)
        self.solo_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                padding: 4px;
            }
            QPushButton:checked {
                background-color: #f57f17;
            }
        """)
        buttons_layout.addWidget(self.solo_btn)
        
        buttons_layout.addStretch()
        main_layout.addLayout(buttons_layout)
        
        # Metering (placeholder)
        meter_layout = QHBoxLayout()
        
        meter_label = QLabel("L")
        meter_label.setMaximumWidth(20)
        meter_layout.addWidget(meter_label)
        
        self.left_meter = QWidget()
        self.left_meter.setMaximumHeight(8)
        self.left_meter.setStyleSheet("background-color: #00aa00; border-radius: 2px;")
        meter_layout.addWidget(self.left_meter)
        
        meter_layout.addSpacing(5)
        
        meter_label_r = QLabel("R")
        meter_label_r.setMaximumWidth(20)
        meter_layout.addWidget(meter_label_r)
        
        self.right_meter = QWidget()
        self.right_meter.setMaximumHeight(8)
        self.right_meter.setStyleSheet("background-color: #00aa00; border-radius: 2px;")
        meter_layout.addWidget(self.right_meter)
        
        main_layout.addLayout(meter_layout)
        
        main_layout.addStretch()
    
    def _on_volume_changed(self):
        """Handle volume slider change"""
        vol_value = self.volume_slider.value()
        self.volume = vol_value / 100.0
        
        # Convert to dB (20 * log10(volume))
        import math
        if self.volume > 0:
            db = 20 * math.log10(self.volume)
        else:
            db = -float('inf')
        
        self.volume_label.setText(f"{db:.1f} dB")
        self.volume_changed.emit(self.track_name, self.volume)
    
    def _on_mute_toggled(self, checked):
        """Handle mute button toggle"""
        self.is_muted = checked
        self.mute_toggled.emit(self.track_name, checked)
    
    def _on_solo_toggled(self, checked):
        """Handle solo button toggle"""
        self.is_solo = checked
        self.solo_toggled.emit(self.track_name, checked)
    
    def set_volume(self, volume: float) -> None:
        """Set volume programmatically"""
        self.volume = max(0.0, min(1.0, volume))
        self.volume_slider.setValue(int(self.volume * 100))
    
    def set_meter_level(self, left: float, right: float) -> None:
        """Update meter display"""
        left_pct = min(100, int(left * 100))
        right_pct = min(100, int(right * 100))
        
        self.left_meter.setMaximumWidth(left_pct)
        self.right_meter.setMaximumWidth(right_pct)

class MixerPanel(QWidget):
    """Main mixer panel with multiple channel strips"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.tracks: Dict[str, AudioChannelStrip] = {}
        self.master_volume = 1.0
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize mixer UI"""
        main_layout = QHBoxLayout()
        self.setLayout(main_layout)
        
        # Scroll area for tracks
        from PyQt6.QtWidgets import QScrollArea
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; }")
        
        # Tracks container
        tracks_widget = QWidget()
        self.tracks_layout = QHBoxLayout()
        tracks_widget.setLayout(self.tracks_layout)
        
        scroll_area.setWidget(tracks_widget)
        main_layout.addWidget(scroll_area)
        
        # Master channel
        master_layout = QVBoxLayout()
        
        master_label = QLabel("MASTER")
        master_label.setStyleSheet("font-weight: bold; font-size: 11pt;")
        master_layout.addWidget(master_label)
        
        self.master_slider = QSlider(Qt.Orientation.Vertical)
        self.master_slider.setMinimum(0)
        self.master_slider.setMaximum(100)
        self.master_slider.setValue(100)
        self.master_slider.setMinimumHeight(150)
        self.master_slider.sliderMoved.connect(self._on_master_volume_changed)
        master_layout.addWidget(self.master_slider)
        
        self.master_volume_label = QLabel("0 dB")
        self.master_volume_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        master_layout.addWidget(self.master_volume_label)
        
        master_layout.addStretch()
        main_layout.addLayout(master_layout)
    
    def add_track(self, track_name: str, track_type: str = "audio") -> AudioChannelStrip:
        """Add audio track to mixer"""
        strip = AudioChannelStrip(track_name, track_type)
        
        # Connect signals
        strip.volume_changed.connect(self._on_track_volume_changed)
        strip.mute_toggled.connect(self._on_track_mute_toggled)
        strip.solo_toggled.connect(self._on_track_solo_toggled)
        
        self.tracks[track_name] = strip
        self.tracks_layout.addWidget(strip)
        
        logger.info(f"Added mixer track: {track_name}")
        return strip
    
    def remove_track(self, track_name: str) -> None:
        """Remove audio track from mixer"""
        if track_name in self.tracks:
            strip = self.tracks[track_name]
            strip.deleteLater()
            del self.tracks[track_name]
            logger.info(f"Removed mixer track: {track_name}")
    
    def set_track_volume(self, track_name: str, volume: float) -> None:
        """Set track volume"""
        if track_name in self.tracks:
            self.tracks[track_name].set_volume(volume)
    
    def get_track_volume(self, track_name: str) -> float:
        """Get track volume"""
        if track_name in self.tracks:
            return self.tracks[track_name].volume
        return 0.0
    
    def _on_track_volume_changed(self, track_name: str, volume: float):
        """Handle track volume change"""
        logger.info(f"Track {track_name} volume: {volume:.2f}")
    
    def _on_track_mute_toggled(self, track_name: str, is_muted: bool):
        """Handle track mute toggle"""
        logger.info(f"Track {track_name} mute: {is_muted}")
    
    def _on_track_solo_toggled(self, track_name: str, is_solo: bool):
        """Handle track solo toggle"""
        logger.info(f"Track {track_name} solo: {is_solo}")
    
    def _on_master_volume_changed(self):
        """Handle master volume change"""
        vol_value = self.master_slider.value()
        self.master_volume = vol_value / 100.0
        
        import math
        if self.master_volume > 0:
            db = 20 * math.log10(self.master_volume)
        else:
            db = -float('inf')
        
        self.master_volume_label.setText(f"{db:.1f} dB")
        logger.info(f"Master volume: {self.master_volume:.2f}")
