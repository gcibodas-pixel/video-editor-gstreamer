"""
Main Application Window
"""

from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QWidget,
    QMenuBar, QMenu, QStatusBar, QSplitter
)
from PyQt6.QtCore import Qt
import logging

logger = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Video Editor - GStreamer + FFmpeg")
        self.setGeometry(100, 100, 1400, 900)
        
        self.init_ui()
        logger.info("Main window initialized")
    
    def init_ui(self):
        """Initialize user interface"""
        # Create main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        layout = QHBoxLayout()
        main_widget.setLayout(layout)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create status bar
        self.statusBar().showMessage("Ready")
        
        # Add placeholder layouts
        layout.addWidget(self.create_placeholder("Timeline Area"))
        layout.addWidget(self.create_placeholder("Monitor Area"))
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        file_menu.addAction("New Project")
        file_menu.addAction("Open Project")
        file_menu.addAction("Save Project")
        file_menu.addSeparator()
        file_menu.addAction("Exit")
        
        # Edit menu
        edit_menu = menubar.addMenu("Edit")
        edit_menu.addAction("Undo")
        edit_menu.addAction("Redo")
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        help_menu.addAction("About")
    
    def create_placeholder(self, text: str):
        """Create placeholder widget"""
        from PyQt6.QtWidgets import QLabel
        label = QLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("border: 1px solid #ccc; background-color: #f0f0f0;")
        return label
