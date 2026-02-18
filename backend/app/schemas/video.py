"""Video schemas for request/response validation."""
from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field


class RoadDirection(BaseModel):
    """Road direction configuration."""
    entry_points: List[List[float]] = Field(
        description="Entry point coordinates [[x1,y1], [x2,y2], ...]"
    )
    exit_points: List[List[float]] = Field(
        description="Exit point coordinates [[x1,y1], [x2,y2], ...]"
    )
    road_vector: Optional[List[float]] = Field(
        default=None,
        description="Expected traffic direction vector [dx, dy]"
    )


class VideoCreate(BaseModel):
    """Schema for creating a new video record."""
    original_name: str
    road_direction: Optional[RoadDirection] = None


class VideoResponse(BaseModel):
    """Schema for video response."""
    id: UUID
    filename: str
    original_name: str
    file_path: str
    duration: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    fps: Optional[float] = None
    upload_date: datetime
    status: str
    road_direction: Optional[dict] = None
    error_message: Optional[str] = None
    violation_count: int = 0

    class Config:
        from_attributes = True


class VideoUpdate(BaseModel):
    """Schema for updating video details."""
    status: Optional[str] = None
    road_direction: Optional[RoadDirection] = None
    error_message: Optional[str] = None
