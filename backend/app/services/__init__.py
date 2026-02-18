"""Services package."""
from app.services.detector import VehicleDetector, Detection, get_detector
from app.services.tracker import VehicleTracker, TrackedVehicle, RoadDirectionConfig
from app.services.ocr import NumberPlateRecognizer, get_recognizer
from app.services.camera import CameraStream, CameraManager, get_camera_manager
from app.services.auth import AuthService, UserService, get_current_user, require_admin
from app.services.storage import CloudStorageService, get_storage_service
from app.services.notification import NotificationService, ReportGenerator, get_notification_service
from app.services.monitoring import monitor, processing_logger, log_violation_detected, log_error, track_time

__all__ = [
    "VehicleDetector",
    "Detection",
    "get_detector",
    "VehicleTracker",
    "TrackedVehicle",
    "RoadDirectionConfig",
    "NumberPlateRecognizer",
    "get_recognizer",
]
