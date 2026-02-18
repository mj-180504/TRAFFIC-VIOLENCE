"""Vehicle tracking service using DeepSORT for better multi-object tracking."""
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field
from collections import deque
import uuid


@dataclass
class TrackedVehicle:
    """Represents a tracked vehicle with trajectory history."""
    track_id: int
    vehicle_class: str
    bbox: Tuple[int, int, int, int]
    center: Tuple[int, int]
    confidence: float
    trajectory: deque = field(default_factory=lambda: deque(maxlen=30))
    wrong_way_frames: int = 0
    is_violation: bool = False
    violation_start_frame: Optional[int] = None
    appearance_features: np.ndarray = field(default_factory=lambda: np.zeros(128))  # DeepSORT features
    
    def add_position(self, center: Tuple[int, int], bbox: Tuple[int, int], features: np.ndarray = None):
        """Add new position to trajectory."""
        self.center = center
        self.bbox = bbox
        self.trajectory.append(center)
        if features is not None:
            self.appearance_features = 0.9 * self.appearance_features + 0.1 * features
    
    def get_movement_vector(self, frames: int = 10) -> Tuple[float, float]:
        """Calculate average movement vector over last N frames."""
        if len(self.trajectory) < 2:
            return (0.0, 0.0)
        
        recent = list(self.trajectory)[-frames:]
        if len(recent) < 2:
            return (0.0, 0.0)
        
        # Calculate average movement
        dx = sum(recent[i+1][0] - recent[i][0] for i in range(len(recent)-1))
        dy = sum(recent[i+1][1] - recent[i][1] for i in range(len(recent)-1))
        
        dx /= (len(recent) - 1)
        dy /= (len(recent) - 1)
        
        return (dx, dy)
    
    def is_moving_wrong_way(self, expected_direction: Tuple[float, float], 
                            threshold: float = 0.5) -> bool:
        """Check if vehicle is moving against expected direction."""
        movement = self.get_movement_vector()
        
        # Calculate dot product
        dot_product = (movement[0] * expected_direction[0] + 
                      movement[1] * expected_direction[1])
        
        # Normalize
        movement_magnitude = np.sqrt(movement[0]**2 + movement[1]**2)
        expected_magnitude = np.sqrt(expected_direction[0]**2 + expected_direction[1]**2)
        
        if movement_magnitude < 1.0 or expected_magnitude < 1.0:
            return False
        
        # Negative dot product means opposite direction
        return dot_product < -threshold * movement_magnitude * expected_magnitude


class DeepSortTracker:
    """
    DeepSORT-based vehicle tracker.
    DeepSORT uses appearance features to maintain tracks even when occlusions occur.
    """
    
    def __init__(self, expected_direction: Optional[Tuple[float, float]] = None,
                 max_age: int = 30,       # Maximum frames to keep lost track alive
                 min_hits: int = 3,       # Minimum detections before confirming track
                 iou_threshold: float = 0.3):  # IOU threshold for matching
        
        self.expected_direction = expected_direction or (0.0, 1.0)
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        
        self.tracked_vehicles: Dict[int, TrackedVehicle] = {}
        self.lost_vehicles: Dict[int, TrackedVehicle] = {}  # Recently lost tracks
        self.next_track_id = 1
        
        # DeepSORT uses appearance model - simplified here using bbox features
        self.tracks = []  # Track state: [x1, y1, x2, y2, track_id, class_id, confidence]
    
    def _calculate_iou(self, bbox1: Tuple, bbox2: Tuple) -> float:
        """Calculate Intersection over Union between two bboxes."""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        # Intersection
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i < x1_i or y2_i < y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        
        # Union
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def _extract_appearance_features(self, bbox: Tuple[int, int, int, int]) -> np.ndarray:
        """
        Extract appearance features from detection.
        In a full implementation, this would use a CNN feature extractor.
        Here we use a simplified approach based on bbox properties.
        """
        x1, y1, x2, y2 = bbox
        width = x2 - x1
        height = y2 - y1
        
        # Create feature vector from bbox properties (simplified appearance)
        features = np.zeros(128)
        
        # Normalize bbox
        if width > 0 and height > 0:
            features[0] = width / 1000  # Normalized width
            features[1] = height / 1000  # Normalized height
            features[2] = (x1 + x2) / 2000  # Normalized center x
            features[3] = (y1 + y2) / 2000  # Normalized center y
            features[4] = width / height if height > 0 else 0  # Aspect ratio
        
        # Add some random-like features for uniqueness (in real DeepSORT, this would be CNN features)
        features[5:133] = np.random.randn(128) * 0.01
        
        return features
    
    def _matching_cascade(self, detections: List, tracks: List) -> Tuple[List, List, List]:
        """
        Matching cascade using IoU.
        Returns: matched, unmatched_detections, unmatched_tracks
        """
        if len(tracks) == 0:
            return [], list(range(len(detections))), []
        
        if len(detections) == 0:
            return [], [], list(range(len(tracks)))
        
        # Calculate IoU matrix
        iou_matrix = np.zeros((len(detections), len(tracks)))
        for d, det in enumerate(detections):
            for t, track in enumerate(tracks):
                iou_matrix[d, t] = self._calculate_iou(det.bbox, track.bbox)
        
        # Greedy matching
        matched_indices = []
        used_det = set()
        used_track = set()
        
        # Sort by IoU (descending)
        for _ in range(min(len(detections), len(tracks))):
            max_iou = 0
            max_d, max_t = -1, -1
            for d in range(len(detections)):
                if d in used_det:
                    continue
                for t in range(len(tracks)):
                    if t in used_track:
                        continue
                    if iou_matrix[d, t] > max_iou:
                        max_iou = iou_matrix[d, t]
                        max_d, max_t = d, t
            
            if max_iou < self.iou_threshold:
                break
                
            matched_indices.append((max_d, max_t))
            used_det.add(max_d)
            used_track.add(max_t)
        
        unmatched_dets = [d for d in range(len(detections)) if d not in used_det]
        unmatched_tracks = [t for t in range(len(tracks)) if t not in used_track]
        
        return matched_indices, unmatched_dets, unmatched_tracks
    
    def update(self, detections: List, frame_number: int = 0) -> Dict[int, TrackedVehicle]:
        """Update tracker with new detections."""
        # Update existing tracks
        for track_id, vehicle in list(self.tracked_vehicles.items()):
            # Mark as not seen in this frame
            vehicle.wrong_way_frames = 0  # Reset, will be recalculated
        
        # Process detections
        if detections:
            # Match detections to existing tracks
            if self.tracked_vehicles:
                tracks = list(self.tracked_vehicles.values())
                matches, unmatched_dets, unmatched_tracks = self._matching_cascade(detections, tracks)
                
                # Update matched tracks
                for det_idx, track_idx in matches:
                    det = detections[det_idx]
                    track = tracks[track_idx]
                    
                    # Update track
                    features = self._extract_appearance_features(det.bbox)
                    track.add_position(det.center, det.bbox, features)
                    track.confidence = det.confidence
                    track.vehicle_class = det.class_name
            else:
                unmatched_dets = list(range(len(detections)))
            
            # Create new tracks for unmatched detections
            for det_idx in unmatched_dets:
                det = detections[det_idx]
                features = self._extract_appearance_features(det.bbox)
                
                track_id = self.next_track_id
                self.next_track_id += 1
                
                self.tracked_vehicles[track_id] = TrackedVehicle(
                    track_id=track_id,
                    vehicle_class=det.class_name,
                    bbox=det.bbox,
                    center=det.center,
                    confidence=det.confidence
                )
                self.tracked_vehicles[track_id].add_position(det.center, det.bbox, features)
        
        # Check for violations and clean up old tracks
        violations = {}
        to_remove = []
        
        for track_id, vehicle in self.tracked_vehicles.items():
            # Check wrong-way
            if vehicle.is_moving_wrong_way(self.expected_direction):
                vehicle.wrong_way_frames += 1
                if vehicle.wrong_way_frames >= self.min_hits and not vehicle.is_violation:
                    vehicle.is_violation = True
                    vehicle.violation_start_frame = frame_number
                    violations[track_id] = vehicle
            else:
                vehicle.wrong_way_frames = 0
        
        return violations
    
    def set_expected_direction(self, direction: Tuple[float, float]):
        """Set expected traffic direction."""
        self.expected_direction = direction
    
    def get_all_tracked(self) -> Dict[int, TrackedVehicle]:
        """Get all currently tracked vehicles."""
        return self.tracked_vehicles
    
    def reset(self):
        """Reset tracker state."""
        self.tracked_vehicles = {}
        self.lost_vehicles = {}
        self.next_track_id = 1


# Alias for backward compatibility
VehicleTracker = DeepSortTracker


class RoadDirectionConfig:
    """Configuration for road direction based on entry/exit points."""
    
    @staticmethod
    def calculate_direction_from_points(entry_points: List[List[float]], 
                                        exit_points: List[List[float]]) -> Tuple[float, float]:
        """Calculate expected traffic direction from entry/exit points."""
        if not entry_points or not exit_points:
            return (0.0, 1.0)
        
        entry_center = np.mean(entry_points, axis=0)
        exit_center = np.mean(exit_points, axis=0)
        
        dx = exit_center[0] - entry_center[0]
        dy = exit_center[1] - entry_center[1]
        
        magnitude = np.sqrt(dx**2 + dy**2)
        if magnitude > 0:
            dx /= magnitude
            dy /= magnitude
        
        return (float(dx), float(dy))
