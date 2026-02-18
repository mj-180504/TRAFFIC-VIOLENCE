"""Video management API endpoints."""
import os
import uuid
import shutil
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.config import settings
from app.models.video import Video, VideoStatus
from app.schemas.video import VideoResponse, VideoCreate, VideoUpdate
from app.schemas.violation import ViolationListResponse, ViolationResponse
from app.services.detector import get_detector
from app.services.tracker import VehicleTracker, RoadDirectionConfig

router = APIRouter(prefix="/api/videos", tags=["Videos"])


def save_upload_file(upload_file: UploadFile, destination: str) -> None:
    """Save uploaded file to destination."""
    with open(destination, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)


@router.post("/upload", response_model=VideoResponse)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    road_direction: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Upload a new traffic video for processing."""
    # Validate file type
    allowed_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm'}
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Generate unique filename
    file_id = uuid.uuid4()
    filename = f"{file_id}{file_ext}"
    file_path = os.path.join(settings.videos_dir, filename)
    
    # Save file
    save_upload_file(file, file_path)
    
    # Parse road direction if provided
    direction_config = None
    if road_direction:
        import json
        try:
            direction_data = json.loads(road_direction)
            direction_config = {
                "entry_points": direction_data.get("entry_points", []),
                "exit_points": direction_data.get("exit_points", []),
            }
        except:
            pass
    
    # Create video record
    video = Video(
        id=file_id,
        filename=filename,
        original_name=file.filename,
        file_path=file_path,
        status=VideoStatus.PENDING,
        road_direction=direction_config
    )
    
    db.add(video)
    db.commit()
    db.refresh(video)
    
    # Start background processing
    background_tasks.add_task(process_video, video.id)
    
    return VideoResponse(
        id=video.id,
        filename=video.filename,
        original_name=video.original_name,
        file_path=video.file_path,
        duration=video.duration,
        width=video.width,
        height=video.height,
        fps=video.fps,
        upload_date=video.upload_date,
        status=video.status.value,
        road_direction=video.road_direction,
        error_message=video.error_message,
        violation_count=0
    )


async def process_video(video_id: str):
    """Process video to detect wrong-way violations."""
    from app.database import SessionLocal
    from app.models.violation import Violation, ViolationStatus
    import cv2
    
    db = SessionLocal()
    try:
        # Get video record
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            return
        
        video.status = VideoStatus.PROCESSING
        db.commit()
        
        # Open video
        cap = cv2.VideoCapture(video.file_path)
        if not cap.isOpened():
            video.status = VideoStatus.FAILED
            video.error_message = "Could not open video file"
            db.commit()
            return
        
        # Get video properties
        video.width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        video.height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        video.fps = cap.get(cv2.CAP_PROP_FPS)
        video.duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / video.fps if video.fps > 0 else 0
        db.commit()
        
        # Initialize detector and tracker
        detector = get_detector()
        
        # Calculate expected direction
        expected_direction = (0.0, 1.0)  # Default: downward
        if video.road_direction:
            entry = video.road_direction.get("entry_points", [])
            exit_pts = video.road_direction.get("exit_points", [])
            if entry and exit_pts:
                expected_direction = RoadDirectionConfig.calculate_direction_from_points(
                    entry, exit_pts
                )
        
        tracker = VehicleTracker(expected_direction=expected_direction)
        
        frame_number = 0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Process frames
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Detect vehicles
            detections = detector.detect(frame)
            
            # Update tracker and check for violations
            violations = tracker.update(detections, frame_number)
            
            # Process violations
            for track_id, vehicle in violations.items():
                if vehicle.is_violation:
                    # Get frame timestamp
                    timestamp = frame_number / video.fps if video.fps > 0 else frame_number
                    
                    # Capture evidence frames
                    evidence_frames = []
                    
                    # Current frame
                    x1, y1, x2, y2 = vehicle.bbox
                    # Add some padding
                    pad = 20
                    x1 = max(0, x1 - pad)
                    y1 = max(0, y1 - pad)
                    x2 = min(frame.shape[1], x2 + pad)
                    y2 = min(frame.shape[0], y2 + pad)
                    
                    vehicle_frame = frame[y1:y2, x1:x2]
                    
                    # Save frame
                    frame_filename = f"violation_{video.id}_{track_id}_{frame_number}.jpg"
                    frame_path = os.path.join(settings.violations_dir, frame_filename)
                    cv2.imwrite(frame_path, vehicle_frame)
                    evidence_frames.append(frame_filename)
                    
                    # Create violation record
                    violation = Violation(
                        video_id=video.id,
                        timestamp=timestamp,
                        frame_number=frame_number,
                        vehicle_class=vehicle.vehicle_class,
                        confidence=vehicle.confidence,
                        bbox_x1=x1 + pad,
                        bbox_y1=y1 + pad,
                        bbox_x2=x2 - pad,
                        bbox_y2=y2 - pad,
                        evidence_frames=evidence_frames,
                        thumbnail_path=frame_path if evidence_frames else None,
                        status=ViolationStatus.PENDING
                    )
                    db.add(violation)
            
            frame_number += 1
            
            # Print progress
            if frame_number % 100 == 0:
                print(f"Processing: {frame_number}/{total_frames} frames")
        
        cap.release()
        
        # Mark video as completed
        video.status = VideoStatus.COMPLETED
        db.commit()
        
    except Exception as e:
        print(f"Error processing video: {e}")
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            video.status = VideoStatus.FAILED
            video.error_message = str(e)
            db.commit()
    finally:
        db.close()


@router.get("", response_model=List[VideoResponse])
def list_videos(
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get list of uploaded videos."""
    query = db.query(Video)
    
    if status:
        query = query.filter(Video.status == VideoStatus(status))
    
    videos = query.order_by(Video.upload_date.desc()).offset(skip).limit(limit).all()
    
    result = []
    for video in videos:
        violation_count = db.query(Violation).filter(Violation.video_id == video.id).count()
        result.append(VideoResponse(
            id=video.id,
            filename=video.filename,
            original_name=video.original_name,
            file_path=video.file_path,
            duration=video.duration,
            width=video.width,
            height=video.height,
            fps=video.fps,
            upload_date=video.upload_date,
            status=video.status.value,
            road_direction=video.road_direction,
            error_message=video.error_message,
            violation_count=violation_count
        ))
    
    return result


@router.get("/{video_id}", response_model=VideoResponse)
def get_video(video_id: str, db: Session = Depends(get_db)):
    """Get video details by ID."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    violation_count = db.query(Violation).filter(Violation.video_id == video.id).count()
    
    return VideoResponse(
        id=video.id,
        filename=video.filename,
        original_name=video.original_name,
        file_path=video.file_path,
        duration=video.duration,
        width=video.width,
        height=video.height,
        fps=video.fps,
        upload_date=video.upload_date,
        status=video.status.value,
        road_direction=video.road_direction,
        error_message=video.error_message,
        violation_count=violation_count
    )


@router.get("/{video_id}/violations", response_model=ViolationListResponse)
def get_video_violations(
    video_id: str,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db)
):
    """Get violations for a specific video."""
    from app.models.violation import Violation
    
    query = db.query(Violation).filter(Violation.video_id == video_id)
    total = query.count()
    
    violations = query.offset((page - 1) * page_size).limit(page_size).all()
    
    return ViolationListResponse(
        items=[ViolationResponse(
            id=v.id,
            video_id=v.video_id,
            timestamp=v.timestamp,
            frame_number=v.frame_number,
            violation_type=v.violation_type.value,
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
            video_original_name=v.video.original_name if v.video else None
        ) for v in violations],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    )


@router.delete("/{video_id}")
def delete_video(video_id: str, db: Session = Depends(get_db)):
    """Delete a video and its violations."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Delete file
    if os.path.exists(video.file_path):
        os.remove(video.file_path)
    
    # Delete violations
    db.query(Violation).filter(Violation.video_id == video_id).delete()
    
    # Delete video record
    db.delete(video)
    db.commit()
    
    return {"message": "Video deleted successfully"}


# Import Violation model for use in the router
from app.models.violation import Violation
