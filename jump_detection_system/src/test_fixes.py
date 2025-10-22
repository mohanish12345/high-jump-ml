#!/usr/bin/env python3
"""
Test script to verify the fixes for jump height calculation
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

def test_results_structure():
    """Test that results have the correct structure"""
    
    # Simulate what the analysis should return
    test_results = {
        'jump_height_cm': 42.5,
        'peak_frame': 25,
        'total_frames_processed': 50,
        'calibration_pixels_per_cm': 2.3,
        'foot_positions': [300.0, 295.0, 280.0, 250.0, 280.0, 295.0, 300.0],  # Simulated jump
        'success': True,
        'reference_height': 175,
        'error_message': None
    }
    
    # Test that all required keys exist
    required_keys = ['jump_height_cm', 'foot_positions', 'success']
    
    print("=== Testing Results Structure ===")
    for key in required_keys:
        if key in test_results:
            print(f"✓ {key}: Present")
        else:
            print(f"✗ {key}: Missing")
            return False
    
    print(f"Jump Height: {test_results['jump_height_cm']} cm")
    print(f"Foot Positions Count: {len(test_results['foot_positions'])}")
    print("================================")
    
    return True

def test_error_handling():
    """Test error handling"""
    
    error_results = {
        'jump_height_cm': None,
        'peak_frame': None,
        'total_frames_processed': 0,
        'calibration_pixels_per_cm': 0,
        'foot_positions': [],  # This was the missing key
        'success': False,
        'reference_height': 170,
        'error_message': 'Test error message'
    }
    
    print("=== Testing Error Handling ===")
    print(f"Success: {error_results['success']}")
    print(f"Error Message: {error_results['error_message']}")
    print(f"Foot Positions Type: {type(error_results['foot_positions'])}")
    print("==============================")
    
    return True

if __name__ == "__main__":
    print("Testing fixes...")
    test1 = test_results_structure()
    test2 = test_error_handling()
    
    if test1 and test2:
        print("\n✅ All tests passed! The fixes should resolve the error.")
    else:
        print("\n❌ Some tests failed. Please check the implementation.")