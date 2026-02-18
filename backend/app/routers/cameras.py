"""Camera management API endpoints for RTSP streams."""
import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.services.camera import CameraConfig, get_camera_manager
from app.services.auth import get_current_user

router = APIRouter(prefix="/api/cameras", tags=["Cameras"])


class CameraCreate(BaseModel):
    """Camera creation schema."""
    rtsp_url: str
    name: str
    location: str = ""
    expected_direction_x: float = 0.0
    expected_direction_y: float = 1.0
    enabled: bool = True


class CameraResponse(BaseModel):
    """Camera response schema."""
    id: str
    name: str
    location: str
    rtsp_url: str
    expected_direction: tuple
    enabled: bool
    status: str = "unknown"
    fps: float = 0.0


# In-memory camera storage (in production, use database)
_cameras = {}


@router.get("", response_model=List[CameraResponse])
def list_cameras():
    """List all configured cameras."""
    manager = get_camera_manager()
    status = manager.get_status()
    
    cameras = []
    for cam_id, cam_config in _cameras.items():
        cam_status = status.get(cam_id, {})
        cameras.append(CameraResponse(
            id=cam_id,
            name=cam_config.name,
            location=cam_config.location,
            rtsp_url=cam_config.rtsp_url,
            expected_direction=cam_config.expected_direction,
            enabled=cam_config.enabled,
            status="running" if cam_status.get('running') else "stopped",
            fps=cam_status.get('fps', 0.0)
        ))
    
    return cameras


@router.post("")
def add_camera(camera: CameraCreate):
    """Add a new RTSP camera."""
    if camera.name in _cameras:
        raise HTTPException(status_code=400, detail="Camera with this name already exists")
    
    cam_id = str(uuid.uuid4())
    config = CameraConfig(
        rtsp_url=camera.rtsp_url,
        name=camera.name,
        location=camera.location,
        expected_direction=(camera.expected_direction_x, camera.expected_direction_y),
        enabled=camera.enabled
    )
    
    _cameras[cam_id] = config
    
    # Start camera if enabled
    if camera.enabled:
        try:
            manager = get_camera_manager()
            manager.add_camera(config)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to start camera: {str(e)}")
    
    return {"id": cam_id, "message": "Camera added successfully"}


@router.get("/{camera_id}")
def get_camera(camera_id: str):
    """Get camera details."""
    if camera_id not in _cameras:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    config = _cameras[camera_id]
    manager = get_camera_manager()
    status = manager.get_status()
    cam_status = status.get(config.name, {})
    
    return CameraResponse(
        id=camera_id,
        name=config.name,
        location=config.location,
        rtsp_url=config.rtsp_url,
        expected_direction=config.expected_direction,
        enabled=config.enabled,
        status="running" if cam_status.get('running') else "stopped",
        fps=cam_status.get('fps', 0.0)
    )


@router.post("/{camera_id}/start")
def start_camera(camera_id: str):
    """Start a camera stream."""
    if camera_id not in _cameras:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    config = _cameras[camera_id]
    
    try:
        manager = get_camera_manager()
        manager.add_camera(config)
        return {"message": "Camera started successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{camera_id}/stop")
def stop_camera(camera_id: str):
    """Stop a camera stream."""
    if camera_id not in _cameras:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    config = _cameras[camera_id]
    
    try:
        manager = get_camera_manager()
        manager.remove_camera(config.name)
        return {"message": "Camera stopped successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{camera_id}")
def delete_camera(camera_id: str):
    """Delete a camera."""
    if camera_id not in _cameras:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    config = _cameras[camera_id]
    
    # Stop if running
    try:
        manager = get_camera_manager()
        manager.remove_camera(config.name)
    except:
        pass
    
    del _cameras[camera_id]
    return {"message": "Camera deleted successfully"}


@router.get("/{camera_id}/frame")
def get_camera_frame(camera_id: str):
    """Get current frame from camera stream."""
    if camera_id not in _cameras:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    config = _cameras[camera_id]
    manager = get_camera_manager()
    
    frames = manager.get_all_frames()
    frame = frames.get(config.name)
    
    if frame is None:
        raise HTTPException(status_code=404, detail="No frame available")
    
    # Return frame as base64
    import cv2
    import base64
    
    _, buffer = cv2.imencode('.jpg', frame)
    frame_base64 = base64.b64encode(buffer).decode('utf-8')
    
    return {"frame": f"data:image/jpeg;base64,{frame_base64}"}
