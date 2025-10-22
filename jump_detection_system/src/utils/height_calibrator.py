import cv2
import numpy as np
from typing import Tuple, Optional

class HeightCalibrator:
    def __init__(self):
        # Average smartphone camera parameters (typical values)
        self.default_focal_length_mm = 4.2
        self.default_sensor_height_mm = 4.8
        
    def calibrate_with_reference(self, reference_height_cm: float, 
                               reference_bbox: Tuple[int, int, int, int]) -> float:
        """Calibrate using reference object of known height"""
        x1, y1, x2, y2 = reference_bbox
        ref_height_pixels = y2 - y1  # height in pixels
        if ref_height_pixels <= 0:
            raise ValueError("Invalid reference bounding box")
            
        pixels_per_cm = ref_height_pixels / reference_height_cm
        return pixels_per_cm
    
    def calibrate_with_assumptions(self, frame_height: int, 
                                 estimated_subject_height_cm: float = 170,
                                 estimated_distance_cm: float = 200) -> float:
        """Calibrate using assumptions about subject height and distance"""
        # Simplified calculation - in practice, you'd need more precise parameters
        pixels_per_cm = frame_height / (estimated_subject_height_cm * 
                                       (estimated_distance_cm / 100))
        return pixels_per_cm
    
    def convert_pixels_to_cm(self, pixel_distance: float, pixels_per_cm: float) -> float:
        """Convert pixel distance to centimeters"""
        return pixel_distance / pixels_per_cm

# Test the calibrator
if __name__ == "__main__":
    calibrator = HeightCalibrator()
    
    # Example: person 170cm tall occupies 400 pixels in height
    pixels_per_cm = calibrator.calibrate_with_reference(170, [100, 100, 200, 500])
    print(f"Calibration: {pixels_per_cm:.2f} pixels per cm")
    
    # Convert jump height
    jump_pixels = 150  # example jump height in pixels
    jump_cm = calibrator.convert_pixels_to_cm(jump_pixels, pixels_per_cm)
    print(f"Jump height: {jump_cm:.2f} cm")
    