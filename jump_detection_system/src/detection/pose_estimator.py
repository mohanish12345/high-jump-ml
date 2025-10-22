import mediapipe as mp
import numpy as np
import cv2
from typing import Optional, List

class PoseEstimator:
    def __init__(self, model_complexity=1, min_detection_confidence=0.5):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=model_complexity,
            enable_segmentation=False,
            min_detection_confidence=min_detection_confidence
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
    def estimate_pose(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """Estimate pose keypoints for a frame"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)
        
        if results.pose_landmarks:
            keypoints = []
            for landmark in results.pose_landmarks.landmark:
                keypoints.append([
                    landmark.x * frame.shape[1],  # x in pixels
                    landmark.y * frame.shape[0],  # y in pixels
                    landmark.visibility
                ])
            return np.array(keypoints)
        return None
    
    def draw_pose(self, frame: np.ndarray, keypoints: Optional[np.ndarray]) -> np.ndarray:
        """Draw pose skeleton on frame"""
        output_frame = frame.copy()
        if keypoints is not None:
            # Convert normalized coordinates back to MediaPipe format for drawing
            h, w = frame.shape[:2]
            mp_frame = np.zeros((h, w, 3), dtype=np.uint8)
            
            # Create dummy image for MediaPipe drawing
            results = self.pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            if results.pose_landmarks:
                self.mp_drawing.draw_landmarks(
                    output_frame,
                    results.pose_landmarks,
                    self.mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
                )
        return output_frame

# Test the pose estimator
if __name__ == "__main__":
    import sys
    sys.path.append('../')
    from utils.frame_extractor import FrameExtractor
    
    extractor = FrameExtractor()
    frames = extractor.extract_frames("data/videos/sample_jump.mp4")
    
    pose_estimator = PoseEstimator()
    keypoints = pose_estimator.estimate_pose(frames[10])
    print(f"Detected {len(keypoints) if keypoints is not None else 0} keypoints")