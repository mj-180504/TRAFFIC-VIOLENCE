"""Application configuration settings."""
import os
from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/wrongway_detector"

    # Application
    app_name: str = "Wrong-Way Detector"
    debug: bool = True
    secret_key: str = "dev-secret-key"

    # File Storage
    upload_dir: str = "./uploads"
    videos_dir: str = "./uploads/videos"
    violations_dir: str = "./uploads/violations"

    # YOLO Settings
    yolo_model: str = "yolov8n.pt"
    confidence_threshold: float = 0.5

    # OCR Settings
    tesseract_cmd: str = "tesseract"

    # Processing
    max_upload_size: int = 524288000  # 500MB

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create directories if they don't exist
        self._create_directories()

    def _create_directories(self):
        """Create necessary directories for file storage."""
        Path(self.upload_dir).mkdir(parents=True, exist_ok=True)
        Path(self.videos_dir).mkdir(parents=True, exist_ok=True)
        Path(self.violations_dir).mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
