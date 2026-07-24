"""
Project Manager Module
Handles project creation, loading, and saving
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class ProjectManager:
    """Manages video editing projects"""
    
    def __init__(self):
        self.project_name = "Untitled Project"
        self.project_path: Optional[Path] = None
        self.timeline_data = {}
        self.metadata = {}
    
    def create_project(self, name: str, path: str) -> None:
        """Create new project"""
        self.project_name = name
        self.project_path = Path(path)
        self.metadata = {
            "name": name,
            "created": datetime.now().isoformat(),
            "version": "1.0"
        }
        logger.info(f"Created project: {name}")
    
    def save_project(self) -> bool:
        """Save project to file"""
        if not self.project_path:
            logger.error("No project path set")
            return False
        
        try:
            project_data = {
                "metadata": self.metadata,
                "timeline": self.timeline_data
            }
            
            with open(self.project_path, 'w') as f:
                json.dump(project_data, f, indent=2)
            
            logger.info(f"Project saved: {self.project_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving project: {e}")
            return False
