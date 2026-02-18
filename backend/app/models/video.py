"""Video model for storing uploaded traffic videos."""
import uuid
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import Column, String, Float, DateTime, Integer, Enum, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class VideoStatus(PyEnum):
    """Video processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Video(Base):
    """Video model representing uploaded traffic videos."""

    __tablename__ = "videos"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String(255), nullable=False)
    original_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    duration = Column(Float, nullable=True)  # in seconds
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    fps = Column(Float, nullable=True)
    upload_date = Column(DateTime, default=datetime.utcnow)
    status = Column(Enum(VideoStatus), default=VideoStatus.PENDING)
    road_direction = Column(JSON, nullable=True)  # Entry/exit points configuration
    error_message = Column(String(500), nullable=True)

    # Relationships
    violations = relationship("Violation", back_populates="video")

    def __repr__(self):
        return f"<Video(id={self.id}, original_name={self.original_name}, status={self.status})>"
