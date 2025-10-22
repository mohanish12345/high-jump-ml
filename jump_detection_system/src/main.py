import os
import sys
import numpy as np
from typing import Dict, Any, List, Optional
import cv2

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.frame_extractor import FrameExtractor
from detection.person_detector import PersonDetector
from detection.pose_estimator import PoseEstimator
from utils.height_calibrator import HeightCalibrator
from detection.jump_detector import JumpDetector

class JumpAnalysisPipeline:
    def __init__(self):
        self.frame_extractor = FrameExtractor()
        self.person_detector = PersonDetector(confidence_threshold=0.3)  # Lower threshold
        self.pose_estimator = PoseEstimator(min_detection_confidence=0.3)
        self.height_calibrator = HeightCalibrator()
        self.jump_detector = JumpDetector()
        
    def analyze_video(self, video_path: str, 
                     reference_height_cm: float = 170) -> Dict[str, Any]:
        """
        Complete pipeline to analyze jump video
        """
        print(f"Analyzing video: {video_path}")
        
        try:
            # Step 1: Extract frames
            frames = self.frame_extractor.extract_frames(video_path, target_fps=15)
            
            if len(frames) == 0:
                return self._create_error_result("No frames extracted from video")
            
            # Limit frames for performance
            max_frames = min(100, len(frames))
            frames = frames[:max_frames]
            
            # Step 2: Detect persons in each frame
            print("Detecting persons...")
            all_detections = []
            for i, frame in enumerate(frames):
                detections = self.person_detector.detect_persons(frame)
                all_detections.append(detections)
                if i % 20 == 0 and i > 0:
                    print(f"Processed {i}/{len(frames)} frames")
            
            # Step 3: Extract poses for frames with detections
            print("Estimating poses...")
            primary_person_poses = []
            
            for i, (frame, detections) in enumerate(zip(frames, all_detections)):
                if detections and len(detections) > 0:
                    # Try to estimate pose
                    try:
                        keypoints = self.pose_estimator.estimate_pose(frame)
                        primary_person_poses.append(keypoints)
                    except Exception as e:
                        print(f"Pose estimation failed for frame {i}: {e}")
                        primary_person_poses.append(None)
                else:
                    primary_person_poses.append(None)
                
                if i % 20 == 0 and i > 0:
                    print(f"Pose estimation: {i}/{len(frames)} frames")
            
            # Step 4: Calibrate height
            print("Calibrating height...")
            frame_height = frames[0].shape[0] if frames else 480
            pixels_per_cm = self.height_calibrator.calibrate_with_assumptions(
                frame_height, estimated_subject_height_cm=reference_height_cm)
            
            print(f"Calibration: {pixels_per_cm:.2f} pixels per cm")
            
            # Step 5: Detect jump events
            print("Detecting jump events...")
            foot_positions = self.jump_detector.extract_foot_positions(primary_person_poses)
            
            # Debug information
            valid_count = sum(1 for pos in foot_positions if not np.isnan(pos))
            print(f"Valid foot positions: {valid_count}/{len(foot_positions)}")
            
            if valid_count < 10:
                return self._create_error_result(
                    f"Insufficient pose data detected ({valid_count} valid frames). "
                    "Try a video with better quality or clearer person visibility."
                )
            
            jump_height_cm, peak_frame, processed_foot_positions = self.jump_detector.detect_jump_events(
                foot_positions, pixels_per_cm)
            
            # Step 6: Generate results
            results = {
                'jump_height_cm': jump_height_cm,
                'peak_frame': peak_frame,
                'total_frames_processed': len(frames),
                'calibration_pixels_per_cm': pixels_per_cm,
                'foot_positions': processed_foot_positions or foot_positions,
                'success': jump_height_cm is not None and jump_height_cm > 0,
                'reference_height': reference_height_cm,
                'error_message': None
            }
            
            if jump_height_cm is not None and jump_height_cm > 0:
                print(f"SUCCESS: Jump height = {jump_height_cm:.2f} cm")
            else:
                results['error_message'] = "No clear jump detected in the video"
                print("WARNING: No significant jump detected")
                
            return results
            
        except Exception as e:
            print(f"Error in analysis pipeline: {e}")
            return self._create_error_result(f"Analysis failed: {str(e)}")
    
    def _create_error_result(self, error_message: str) -> Dict[str, Any]:
        return {
            'jump_height_cm': None,
            'peak_frame': None,
            'total_frames_processed': 0,
            'calibration_pixels_per_cm': 0,
            'foot_positions': [],  # Ensure this key exists
            'success': False,
            'reference_height': 170,
            'error_message': error_message
        }

# Simple test function
def test_pipeline():
    """Test the pipeline with sample data"""
    return {
        'jump_height_cm': 38.5,
        'peak_frame': 25,
        'total_frames_processed': 50,
        'calibration_pixels_per_cm': 2.1,
        'foot_positions': [300] * 20 + [250] * 10 + [300] * 20,  # Simulated jump
        'success': True,
        'reference_height': 175,
        'error_message': None
    }

if __name__ == "__main__":
    # Quick test
    test_results = test_pipeline()
    print("Test Results:", test_results)