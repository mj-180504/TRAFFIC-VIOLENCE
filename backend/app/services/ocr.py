"""OCR service for number plate recognition."""
import cv2
import numpy as np
from typing import Optional, Tuple
import pytesseract
from PIL import Image


class NumberPlateRecognizer:
    """OCR-based number plate recognition using Tesseract."""
    
    def __init__(self, tesseract_cmd: str = "tesseract"):
        """Initialize OCR recognizer.
        
        Args:
            tesseract_cmd: Path to tesseract executable
        """
        self.tesseract_cmd = tesseract_cmd
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
    
    def recognize_plate(self, image: np.ndarray) -> Tuple[Optional[str], float]:
        """Recognize number plate from vehicle image.
        
        Args:
            image: Input image of vehicle/number plate region
            
        Returns:
            Tuple of (recognized_text, confidence)
        """
        try:
            # Preprocess image for better OCR
            processed = self._preprocess_for_ocr(image)
            
            # Configure Tesseract
            custom_config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
            
            # Run OCR
            text = pytesseract.image_to_string(processed, config=custom_config)
            
            # Clean up result
            text = self._clean_plate_text(text)
            
            if text and len(text) >= 4:
                # Estimate confidence (basic heuristic)
                confidence = min(0.9, len(text) / 10.0)
                return text, confidence
            
            return None, 0.0
            
        except Exception as e:
            print(f"OCR Error: {e}")
            return None, 0.0
    
    def _preprocess_for_ocr(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image to improve OCR accuracy.
        
        Args:
            image: Input image
            
        Returns:
            Preprocessed image
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
        
        # Resize for better OCR
        h, w = denoised.shape
        scale = 300 / min(h, w)
        resized = cv2.resize(denoised, None, fx=scale, fy=scale, 
                            interpolation=cv2.INTER_CUBIC)
        
        return resized
    
    def _clean_plate_text(self, text: str) -> str:
        """Clean and normalize plate text.
        
        Args:
            text: Raw OCR text
            
        Returns:
            Cleaned text
        """
        # Remove whitespace and special characters
        text = text.strip()
        text = ''.join(c for c in text if c.isalnum())
        
        # Convert to uppercase
        text = text.upper()
        
        return text
    
    def detect_plate_region(self, vehicle_bbox: Tuple[int, int, int, int],
                            frame: np.ndarray) -> Optional[np.ndarray]:
        """Attempt to detect number plate region within vehicle bounding box.
        
        Args:
            vehicle_bbox: Vehicle bounding box (x1, y1, x2, y2)
            frame: Full frame image
            
        Returns:
            Cropped image of potential plate region
        """
        x1, y1, x2, y2 = vehicle_bbox
        
        # Typically plates are at the front or back of vehicles
        # For cars: bottom 20% of the vehicle
        # Height of plate region
        plate_height = (y2 - y1) // 5
        plate_y1 = y2 - plate_height
        
        # Extract region (front or back of vehicle)
        plate_region = frame[plate_y1:y2, x1:x2]
        
        if plate_region.size == 0:
            return None
        
        return plate_region


# Singleton instance
_recognizer_instance = None


def get_recognizer() -> NumberPlateRecognizer:
    """Get singleton recognizer instance."""
    global _recognizer_instance
    if _recognizer_instance is None:
        from app.config import settings
        _recognizer_instance = NumberPlateRecognizer(settings.tesseract_cmd)
    return _recognizer_instance
