"""Violation schemas for request/response validation."""
from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field


class ViolationCreate(BaseModel):
    """Schema for creating a new violation."""
    video_id: UUID
    timestamp: float
    frame_number: int
    violation_type: str = "wrong_way"
    vehicle_class: str
    confidence: float
    bbox_x1: Optional[float] = None
    bbox_y1: Optional[float] = None
    bbox_x2: Optional[float] = None
    bbox_y2: Optional[float] = None
    evidence_frames: Optional[List[str]] = None
    thumbnail_path: Optional[str] = None
    plate_number: Optional[str] = None
    plate_confidence: Optional[float] = None
    plate_image_path: Optional[str] = None


class ViolationResponse(BaseModel):
    """Schema for violation response."""
    id: UUID
    video_id: UUID
    timestamp: float
    frame_number: int
    violation_type: str
    vehicle_class: str
    confidence: float
    bbox_x1: Optional[float] = None
    bbox_y1: Optional[float] = None
    bbox_x2: Optional[float] = None
    bbox_y2: Optional[float] = None
    evidence_frames: Optional[List[str]] = None
    thumbnail_path: Optional[str] = None
    plate_number: Optional[str] = None
    plate_confidence: Optional[float] = None
    plate_image_path: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    notes: Optional[str] = None
    
    # Video info for response
    video_original_name: Optional[str] = None

    class Config:
        from_attributes = True


class ViolationUpdate(BaseModel):
    """Schema for updating a violation."""
    status: Optional[str] = None
    plate_number: Optional[str] = None
    notes: Optional[str] = None


class ViolationListResponse(BaseModel):
    """Schema for paginated violation list."""
    items: List[ViolationResponse]
    total: int
    page: int
    page_size: int
    pages: int


class ViolationStats(BaseModel):
    """Schema for violation statistics."""
    total_violations: int
    today_violations: int
    pending_count: int
    confirmed_count: int
    false_positive_count: int
    by_vehicle_type: dict
