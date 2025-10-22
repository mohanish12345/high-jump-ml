import cv2
import os
from typing import List
import numpy as np

class FrameExtractor:
    def __init__(self):
        pass
    
    def extract_frames(self, video_path: str, target_fps: int = 30) -> List[np.ndarray]:
        """
        Extract frames at target FPS for smooth pose tracking
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")
            
        cap = cv2.VideoCapture(video_path)
        original_fps = cap.get(cv2.CAP_PROP_FPS)
        
        frames = []
        frame_count = 0
        sampling_rate = max(1, int(original_fps / target_fps))
        
        print(f"Original FPS: {original_fps}, Sampling every {sampling_rate} frames")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Sample frames to achieve target_fps
            if frame_count % sampling_rate == 0:
                frames.append(frame)
                
            frame_count += 1
        
        cap.release()
        print(f"Extracted {len(frames)} frames")
        return frames
    
    def save_frames(self, frames: List[np.ndarray], output_dir: str):
        """Save extracted frames to directory"""
        os.makedirs(output_dir, exist_ok=True)
        for i, frame in enumerate(frames):
            cv2.imwrite(os.path.join(output_dir, f"frame_{i:04d}.jpg"), frame)

# Test the frame extractor
if __name__ == "__main__":
    extractor = FrameExtractor()
    frames = extractor.extract_frames("data/videos/sample_jump.mp4")
    extractor.save_frames(frames, "data/output/extracted_frames")