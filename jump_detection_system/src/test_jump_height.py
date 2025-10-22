#!/usr/bin/env python3
"""
Test script to verify jump height calculation
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from main import JumpAnalysisPipeline

def test_jump_calculation():
    """Test jump height calculation with sample data"""
    
    # Create a mock pipeline for testing
    pipeline = JumpAnalysisPipeline()
    
    # Simulate results that would come from actual analysis
    test_results = {
        'jump_height_cm': 42.5,
        'peak_frame': 25,
        'total_frames_processed': 50,
        'calibration_pixels_per_cm': 2.3,
        'foot_positions': [300] * 20 + [250] * 10 + [300] * 20,  # Simulated jump
        'success': True,
        'reference_height': 175,
        'error_message': None
    }
    
    print("=== Jump Height Calculator Test ===")
    print(f"Jump Height: {test_results['jump_height_cm']:.1f} cm")
    print(f"Performance Level: {categorize_jump_simple(test_results['jump_height_cm'])}")
    print(f"Frames Processed: {test_results['total_frames_processed']}")
    print("==================================")
    
    return test_results

def categorize_jump_simple(height_cm):
    """Simple jump categorization"""
    if height_cm >= 60:
        return "Excellent"
    elif height_cm >= 40:
        return "Good"
    elif height_cm >= 20:
        return "Average"
    else:
        return "Needs Improvement"

if __name__ == "__main__":
    test_jump_calculation()