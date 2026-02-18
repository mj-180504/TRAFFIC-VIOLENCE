"""Violation management API endpoints."""
import uuid
from datetime import datetime, timedelta
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.violation import Violation, ViolationStatus, ViolationType
from app.models.video import Video
from app.schemas.violation import (
    ViolationResponse,
    ViolationUpdate,
    ViolationListResponse,
    ViolationStats
)

router = APIRouter(prefix="/api/violations", tags=["Violations"])


@router.get("", response_model=ViolationListResponse)
def list_violations(
    page: int = 1,
    page_size: int = 20,
    status: Optional[str] = None,
    vehicle_class: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get list of violations with filtering."""
    query = db.query(Violation)
    
    # Apply filters
    if status:
        query = query.filter(Violation.status == status)
    
    if vehicle_class:
        query = query.filter(Violation.vehicle_class == vehicle_class)
    
    if start_date:
        query = query.filter(Violation.created_at >= start_date)
    
    if end_date:
        query = query.filter(Violation.created_at <= end_date)
    
    if search:
        query = query.filter(Violation.plate_number.ilike(f"%{search}%"))
    
    # Get total count
    total = query.count()
    
    # Paginate
    violations = query.order_by(Violation.created_at.desc())\
        .offset((page - 1) * page_size)\
        .limit(page_size)\
        .all()
    
    # Build response with video info
    items = []
    for v in violations:
        video = db.query(Video).filter(Video.id == v.video_id).first()
        items.append(ViolationResponse(
            id=v.id,
            video_id=v.video_id,
            timestamp=v.timestamp,
            frame_number=v.frame_number,
            violation_type=v.violation_type,
            vehicle_class=v.vehicle_class,
            confidence=v.confidence,
            bbox_x1=v.bbox_x1,
            bbox_y1=v.bbox_y1,
            bbox_x2=v.bbox_x2,
            bbox_y2=v.bbox_y2,
            evidence_frames=v.evidence_frames,
            thumbnail_path=v.thumbnail_path,
            plate_number=v.plate_number,
            plate_confidence=v.plate_confidence,
            plate_image_path=v.plate_image_path,
            status=v.status.value,
            created_at=v.created_at,
            updated_at=v.updated_at,
            notes=v.notes,
            video_original_name=video.original_name if video else None
        ))
    
    return ViolationListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size if page_size > 0 else 0
    )


@router.get("/stats")
def get_violation_stats(db: Session = Depends(get_db)):
    """Get violation statistics."""
    from datetime import datetime, timedelta
    from sqlalchemy import func
    
    # Get total violations
    total = db.query(func.count(Violation.id)).scalar() or 0
    
    # Get today's violations
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_count = db.query(func.count(Violation.id)).filter(
        Violation.created_at >= today_start
    ).scalar() or 0
    
    # Get status counts
    pending = db.query(func.count(Violation.id)).filter(
        Violation.status == "pending"
    ).scalar() or 0
    
    confirmed = db.query(func.count(Violation.id)).filter(
        Violation.status == "confirmed"
    ).scalar() or 0
    
    false_positive = db.query(func.count(Violation.id)).filter(
        Violation.status == "false_positive"
    ).scalar() or 0
    
    # Get by vehicle type
    vehicle_types = db.query(
        Violation.vehicle_class,
        func.count(Violation.id)
    ).group_by(Violation.vehicle_class).all()
    
    by_vehicle_type = {vt: count for vt, count in vehicle_types}
    
    return {
        "total_violations": total,
        "today_violations": today_count,
        "pending_count": pending,
        "confirmed_count": confirmed,
        "false_positive_count": false_positive,
        "by_vehicle_type": by_vehicle_type
    }


@router.get("/{violation_id}", response_model=ViolationResponse)
def get_violation(violation_id: str, db: Session = Depends(get_db)):
    """Get violation details by ID."""
    from app.models.video import Video
    
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    video = db.query(Video).filter(Video.id == violation.video_id).first()
    
    return ViolationResponse(
        id=violation.id,
        video_id=violation.video_id,
        timestamp=violation.timestamp,
        frame_number=violation.frame_number,
        violation_type=violation.violation_type.value,
        vehicle_class=violation.vehicle_class,
        confidence=violation.confidence,
        bbox_x1=violation.bbox_x1,
        bbox_y1=violation.bbox_y1,
        bbox_x2=violation.bbox_x2,
        bbox_y2=violation.bbox_y2,
        evidence_frames=violation.evidence_frames,
        thumbnail_path=violation.thumbnail_path,
        plate_number=violation.plate_number,
        plate_confidence=violation.plate_confidence,
        plate_image_path=violation.plate_image_path,
        status=violation.status.value,
        created_at=violation.created_at,
        updated_at=violation.updated_at,
        notes=violation.notes,
        video_original_name=video.original_name if video else None
    )


@router.patch("/{violation_id}", response_model=ViolationResponse)
def update_violation(
    violation_id: str,
    update: ViolationUpdate,
    db: Session = Depends(get_db)
):
    """Update violation status or notes."""
    from app.models.video import Video
    
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    # Update fields
    if update.status:
        violation.status = ViolationStatus(update.status)
    
    if update.plate_number is not None:
        violation.plate_number = update.plate_number
    
    if update.notes is not None:
        violation.notes = update.notes
    
    db.commit()
    db.refresh(violation)
    
    video = db.query(Video).filter(Video.id == violation.video_id).first()
    
    return ViolationResponse(
        id=violation.id,
        video_id=violation.video_id,
        timestamp=violation.timestamp,
        frame_number=violation.frame_number,
        violation_type=violation.violation_type.value,
        vehicle_class=violation.vehicle_class,
        confidence=violation.confidence,
        bbox_x1=violation.bbox_x1,
        bbox_y1=violation.bbox_y1,
        bbox_x2=violation.bbox_x2,
        bbox_y2=violation.bbox_y2,
        evidence_frames=violation.evidence_frames,
        thumbnail_path=violation.thumbnail_path,
        plate_number=violation.plate_number,
        plate_confidence=violation.plate_confidence,
        plate_image_path=violation.plate_image_path,
        status=violation.status.value,
        created_at=violation.created_at,
        updated_at=violation.updated_at,
        notes=violation.notes,
        video_original_name=video.original_name if video else None
    )


@router.post("/{violation_id}/confirm", response_model=ViolationResponse)
def confirm_violation(violation_id: str, db: Session = Depends(get_db)):
    """Mark violation as confirmed."""
    from app.models.video import Video
    
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    violation.status = ViolationStatus.CONFIRMED
    db.commit()
    db.refresh(violation)
    
    video = db.query(Video).filter(Video.id == violation.video_id).first()
    
    return ViolationResponse(
        id=violation.id,
        video_id=violation.video_id,
        timestamp=violation.timestamp,
        frame_number=violation.frame_number,
        violation_type=violation.violation_type.value,
        vehicle_class=violation.vehicle_class,
        confidence=violation.confidence,
        bbox_x1=violation.bbox_x1,
        bbox_y1=violation.bbox_y1,
        bbox_x2=violation.bbox_x2,
        bbox_y2=violation.bbox_y2,
        evidence_frames=violation.evidence_frames,
        thumbnail_path=violation.thumbnail_path,
        plate_number=violation.plate_number,
        plate_confidence=violation.plate_confidence,
        plate_image_path=violation.plate_image_path,
        status=violation.status.value,
        created_at=violation.created_at,
        updated_at=violation.updated_at,
        notes=violation.notes,
        video_original_name=video.original_name if video else None
    )


@router.post("/{violation_id}/false-positive", response_model=ViolationResponse)
def mark_false_positive(violation_id: str, db: Session = Depends(get_db)):
    """Mark violation as false positive."""
    from app.models.video import Video
    
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    violation.status = ViolationStatus.FALSE_POSITIVE
    db.commit()
    db.refresh(violation)
    
    video = db.query(Video).filter(Video.id == violation.video_id).first()
    
    return ViolationResponse(
        id=violation.id,
        video_id=violation.video_id,
        timestamp=violation.timestamp,
        frame_number=violation.frame_number,
        violation_type=violation.violation_type.value,
        vehicle_class=violation.vehicle_class,
        confidence=violation.confidence,
        bbox_x1=violation.bbox_x1,
        bbox_y1=violation.bbox_y1,
        bbox_x2=violation.bbox_x2,
        bbox_y2=violation.bbox_y2,
        evidence_frames=violation.evidence_frames,
        thumbnail_path=violation.thumbnail_path,
        plate_number=violation.plate_number,
        plate_confidence=violation.plate_confidence,
        plate_image_path=violation.plate_image_path,
        status=violation.status.value,
        created_at=violation.created_at,
        updated_at=violation.updated_at,
        notes=violation.notes,
        video_original_name=video.original_name if video else None
    )


@router.delete("/{violation_id}")
def delete_violation(violation_id: str, db: Session = Depends(get_db)):
    """Delete a violation."""
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    db.delete(violation)
    db.commit()
    
    return {"message": "Violation deleted successfully"}


@router.get("/{violation_id}/evidence/{frame_index}")
def get_evidence_frame(
    violation_id: str,
    frame_index: int = 0,
    db: Session = Depends(get_db)
):
    """Get evidence frame image."""
    from app.config import settings
    
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    if not violation.evidence_frames or frame_index >= len(violation.evidence_frames):
        raise HTTPException(status_code=404, detail="Frame not found")
    
    frame_filename = violation.evidence_frames[frame_index]
    frame_path = settings.violations_dir + "/" + frame_filename
    
    return FileResponse(frame_path, media_type="image/jpeg")


# Import Video model for use in the router
from app.models.video import Video
