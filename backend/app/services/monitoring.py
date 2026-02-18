"""Logging and monitoring service for tracking system performance."""
import time
import logging
from datetime import datetime
from typing import Dict, Optional
from functools import wraps
from collections import defaultdict
import threading

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("WrongWayDetector")


class PerformanceMonitor:
    """Monitor and track system performance metrics."""
    
    def __init__(self):
        self.metrics: Dict[str, list] = defaultdict(list)
        self.lock = threading.Lock()
        self.start_time = time.time()
    
    def record_metric(self, name: str, value: float):
        """Record a performance metric."""
        with self.lock:
            self.metrics[name].append({
                'timestamp': time.time(),
                'value': value
            })
            # Keep only last 1000 entries
            if len(self.metrics[name]) > 1000:
                self.metrics[name] = self.metrics[name][-1000:]
    
    def get_metrics(self, name: str) -> Dict:
        """Get metrics summary for a specific metric."""
        with self.lock:
            values = [m['value'] for m in self.metrics.get(name, [])]
            if not values:
                return {'count': 0, 'avg': 0, 'min': 0, 'max': 0}
            
            return {
                'count': len(values),
                'avg': sum(values) / len(values),
                'min': min(values),
                'max': max(values),
                'latest': values[-1]
            }
    
    def get_all_metrics(self) -> Dict:
        """Get all metrics summary."""
        return {
            name: self.get_metrics(name) 
            for name in self.metrics.keys()
        }
    
    def get_uptime(self) -> float:
        """Get system uptime in seconds."""
        return time.time() - self.start_time


class ProcessingLogger:
    """Logger for video processing operations."""
    
    def __init__(self):
        self.current_processing: Dict[str, dict] = {}
        self.processing_history: list = []
        self.lock = threading.Lock()
    
    def start_processing(self, video_id: str, filename: str):
        """Log start of video processing."""
        with self.lock:
            self.current_processing[video_id] = {
                'video_id': video_id,
                'filename': filename,
                'start_time': time.time(),
                'frames_processed': 0,
                'violations_found': 0,
                'status': 'processing'
            }
            logger.info(f"Started processing video: {filename} ({video_id})")
    
    def update_progress(self, video_id: str, frames: int, violations: int):
        """Update processing progress."""
        with self.lock:
            if video_id in self.current_processing:
                self.current_processing[video_id]['frames_processed'] = frames
                self.current_processing[video_id]['violations_found'] = violations
    
    def end_processing(self, video_id: str, status: str, error: str = None):
        """Log end of video processing."""
        with self.lock:
            if video_id in self.current_processing:
                processing = self.current_processing.pop(video_id)
                processing['end_time'] = time.time()
                processing['duration'] = processing['end_time'] - processing['start_time']
                processing['status'] = status
                processing['error'] = error
                
                self.processing_history.append(processing)
                logger.info(
                    f"Finished processing video: {processing['filename']} - "
                    f"Status: {status}, Duration: {processing['duration']:.2f}s"
                )
    
    def get_current_processing(self) -> list:
        """Get list of currently processing videos."""
        with self.lock:
            return list(self.current_processing.values())
    
    def get_history(self, limit: int = 50) -> list:
        """Get processing history."""
        with self.lock:
            return self.processing_history[-limit:]


def track_time(metric_name: str):
    """Decorator to track execution time of functions."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = time.time()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                duration = time.time() - start
                monitor.record_metric(metric_name, duration)
                logger.debug(f"{func.__name__} took {duration:.3f}s")
        return wrapper
    return decorator


# Global instances
monitor = PerformanceMonitor()
processing_logger = ProcessingLogger()


def log_violation_detected(violation_data: dict):
    """Log detected violation."""
    logger.info(
        f"VIOLATION DETECTED: {violation_data.get('vehicle_class')} "
        f"at {violation_data.get('timestamp')} - "
        f"Confidence: {violation_data.get('confidence', 0):.2f}"
    )


def log_error(error: Exception, context: str = ""):
    """Log error with context."""
    logger.error(f"ERROR in {context}: {str(error)}", exc_info=True)
