"""Real-time RTSP camera integration service."""
import cv2
import threading
import queue
import time
from typing import Dict, Optional, Callable
from dataclasses import dataclass
import numpy as np


@dataclass
class CameraConfig:
    """Configuration for RTSP camera stream."""
    rtsp_url: str
    name: str
    location: str = ""
    expected_direction: tuple = (0.0, 1.0)  # Default: downward
    enabled: bool = True


class CameraStream:
    """Handle RTSP camera stream with frame processing."""
    
    def __init__(self, config: CameraConfig, detector, tracker):
        self.config = config
        self.detector = detector
        self.tracker = tracker
        self.capture = None
        self.is_running = False
        self.thread = None
        self.frame_queue = queue.Queue(maxsize=10)
        self.callback: Optional[Callable] = None
        self.fps = 0
        self.frame_count = 0
        self.last_fps_time = time.time()
    
    def start(self):
        """Start the camera stream."""
        if self.is_running:
            return
        
        self.capture = cv2.VideoCapture(self.config.rtsp_url)
        if not self.capture.isOpened():
            raise RuntimeError(f"Failed to open camera: {self.config.rtsp_url}")
        
        self.is_running = True
        self.thread = threading.Thread(target=self._process_frames, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Stop the camera stream."""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=2)
        if self.capture:
            self.capture.release()
    
    def _process_frames(self):
        """Process frames from the camera stream."""
        while self.is_running:
            ret, frame = self.capture.read()
            if not ret:
                time.sleep(1)
                continue
            
            # Calculate FPS
            self.frame_count += 1
            current_time = time.time()
            if current_time - self.last_fps_time >= 1.0:
                self.fps = self.frame_count / (current_time - self.last_fps_time)
                self.frame_count = 0
                self.last_fps_time = current_time
            
            # Detect vehicles
            detections = self.detector.detect(frame)
            
            # Update tracker and check for violations
            violations = self.tracker.update(detections, self.frame_count)
            
            # Process violations
            for track_id, vehicle in violations.items():
                if vehicle.is_violation and self.callback:
                    self.callback({
                        'camera': self.config.name,
                        'location': self.config.location,
                        'timestamp': time.time(),
                        'vehicle_class': vehicle.vehicle_class,
                        'bbox': vehicle.bbox,
                        'confidence': vehicle.confidence
                    })
            
            # Draw detections on frame
            annotated_frame = self.detector.draw_detections(frame, detections)
            
            # Add camera info overlay
            cv2.putText(annotated_frame, f"{self.config.name}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(annotated_frame, f"FPS: {self.fps:.1f}", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Put frame in queue (non-blocking)
            try:
                self.frame_queue.put_nowait(annotated_frame)
            except queue.Full:
                try:
                    self.frame_queue.get_nowait()
                    self.frame_queue.put_nowait(annotated_frame)
                except queue.Empty:
                    pass
    
    def get_frame(self) -> Optional[np.ndarray]:
        """Get the latest frame from the stream."""
        try:
            return self.frame_queue.get_nowait()
        except queue.Empty:
            return None
    
    def set_violation_callback(self, callback: Callable):
        """Set callback for violation events."""
        self.callback = callback


class CameraManager:
    """Manage multiple camera streams."""
    
    def __init__(self, detector, tracker):
        self.detector = detector
        self.tracker = tracker
        self.cameras: Dict[str, CameraStream] = {}
    
    def add_camera(self, config: CameraConfig) -> CameraStream:
        """Add and start a new camera."""
        tracker = self.tracker.__class__(expected_direction=config.expected_direction)
        camera = CameraStream(config, self.detector, tracker)
        camera.start()
        self.cameras[config.name] = camera
        return camera
    
    def remove_camera(self, name: str):
        """Remove a camera."""
        if name in self.cameras:
            self.cameras[name].stop()
            del self.cameras[name]
    
    def get_all_frames(self) -> Dict[str, np.ndarray]:
        """Get latest frames from all cameras."""
        return {
            name: camera.get_frame() 
            for name, camera in self.cameras.items()
            if camera.get_frame() is not None
        }
    
    def get_status(self) -> Dict:
        """Get status of all cameras."""
        return {
            name: {
                'running': camera.is_running,
                'fps': camera.fps,
                'enabled': camera.config.enabled
            }
            for name, camera in self.cameras.items()
        }


# Singleton instance
_camera_manager = None


def get_camera_manager(detector=None, tracker=None) -> CameraManager:
    """Get singleton camera manager."""
    global _camera_manager
    if _camera_manager is None:
        if detector is None or tracker is None:
            from app.services.detector import get_detector
            from app.services.tracker import VehicleTracker
            detector = get_detector()
            tracker = VehicleTracker()
        _camera_manager = CameraManager(detector, tracker)
    return _camera_manager
