"""Vehicle detection service using YOLO."""
import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass

from app.config import settings


@dataclass
class Detection:
    """Single vehicle detection result."""
    class_id: int
    class_name: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    
    @property
    def center(self) -> Tuple[int, int]:
        """Get center of bounding box."""
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) // 2, (y1 + y2) // 2)


class VehicleDetector:
    """YOLO-based vehicle detector for traffic videos."""
    
    # COCO vehicle class IDs
    VEHICLE_CLASSES = {
        2: "car",
        3: "motorcycle",
        5: "bus",
        7: "truck"
    }
    
    def __init__(self, model_name: str = "yolov8n.pt"):
        """Initialize YOLO model.
        
        Args:
            model_name: Name of YOLO model to use
        """
        self.model_name = model_name
        self.confidence_threshold = settings.confidence_threshold
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load YOLO model from Ultralytics."""
        try:
            from ultralytics import YOLO
            self.model = YOLO(self.model_name)
            print(f"Loaded YOLO model: {self.model_name}")
        except Exception as e:
            print(f"Error loading YOLO model: {e}")
            raise
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Detect vehicles in a frame.
        
        Args:
            frame: Input frame as numpy array (BGR format)
            
        Returns:
            List of Detection objects
        """
        if self.model is None:
            self._load_model()
        
        # Run inference
        results = self.model(frame, conf=self.confidence_threshold, verbose=False)
        
        detections = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                class_id = int(box.cls[0])
                
                # Only detect vehicles
                if class_id not in self.VEHICLE_CLASSES:
                    continue
                
                # Extract bounding box coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0])
                
                detection = Detection(
                    class_id=class_id,
                    class_name=self.VEHICLE_CLASSES[class_id],
                    confidence=confidence,
                    bbox=(int(x1), int(y1), int(x2), int(y2))
                )
                detections.append(detection)
        
        return detections
    
    def detect_with_tracking_ids(self, frame: np.ndarray, 
                                   tracker) -> Tuple[List[Detection], List[int]]:
        """Detect vehicles and get tracking IDs.
        
        Args:
            frame: Input frame as numpy array
            tracker: SORT tracker instance
            
        Returns:
            Tuple of (detections, tracking_ids)
        """
        detections = self.detect(frame)
        
        if not detections:
            return [], []
        
        # Convert to format for tracker
        dets = []
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            dets.append([x1, y1, x2, y2, det.confidence])
        
        dets = np.array(dets)
        tracked_objects = tracker.update(dets)
        
        tracking_ids = []
        for obj in tracked_objects:
            tracking_ids.append(int(obj[4]))  # ID is the 5th element
        
        return detections, tracking_ids
    
    @staticmethod
    def draw_detections(frame: np.ndarray, 
                        detections: List[Detection],
                        tracking_ids: Optional[List[int]] = None) -> np.ndarray:
        """Draw bounding boxes on frame.
        
        Args:
            frame: Input frame
            detections: List of detections
            tracking_ids: Optional list of tracking IDs
            
        Returns:
            Frame with drawn bounding boxes
        """
        output = frame.copy()
        
        for i, det in enumerate(detections):
            x1, y1, x2, y2 = det.bbox
            
            # Color based on class
            color = (0, 255, 0)  # Green for vehicles
            if det.class_name == "truck":
                color = (255, 0, 0)  # Blue for trucks
            elif det.class_name == "bus":
                color = (0, 0, 255)  # Red for buses
            
            # Draw rectangle
            cv2.rectangle(output, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{det.class_name}: {det.confidence:.2f}"
            if tracking_ids and i < len(tracking_ids):
                label = f"ID {tracking_ids[i]}: {label}"
            
            cv2.putText(output, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return output


# Singleton instance
_detector_instance = None


def get_detector() -> VehicleDetector:
    """Get singleton detector instance."""
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = VehicleDetector()
    return _detector_instance
