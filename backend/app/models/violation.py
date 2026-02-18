"""Violation model for storing detected traffic violations."""
import uuid
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import Column, String, Float, DateTime, Integer, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class ViolationType(PyEnum):
    """Type of traffic violation."""
    WRONG_WAY = "wrong_way"
    SPEEDING = "speeding"
    RED_LIGHT = "red_light"


class ViolationStatus(PyEnum):
    """Status of the violation."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FALSE_POSITIVE = "false_positive"


class Violation(Base):
    """Violation model representing detected traffic violations."""

    __tablename__ = "violations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    video_id = Column(String(36), ForeignKey("videos.id"), nullable=False)
    
    # Timestamp in video (in seconds)
    timestamp = Column(Float, nullable=False)
    frame_number = Column(Integer, nullable=False)
    
    # Violation details
    violation_type = Column(String(20), default="wrong_way")
    
    # Vehicle information
    vehicle_class = Column(String(50), nullable=False)  # car, truck, bus, motorcycle
    confidence = Column(Float, nullable=False)
    
    # Bounding box coordinates
    bbox_x1 = Column(Float, nullable=True)
    bbox_y1 = Column(Float, nullable=True)
    bbox_x2 = Column(Float, nullable=True)
    bbox_y2 = Column(Float, nullable=True)
    
    # Evidence frames (paths to saved frames)
    evidence_frames = Column(JSON, nullable=True)  # List of file paths
    thumbnail_path = Column(String(500), nullable=True)
    
    # Number plate information (optional OCR)
    plate_number = Column(String(20), nullable=True)
    plate_confidence = Column(Float, nullable=True)
    plate_image_path = Column(String(500), nullable=True)
    
    # Status
    status = Column(String(20), default="pending")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Notes
    notes = Column(String(1000), nullable=True)

    # Relationships
    video = relationship("Video", back_populates="violations")

    def __repr__(self):
        return f"<Violation(id={self.id}, type={self.violation_type}, status={self.status})>"
