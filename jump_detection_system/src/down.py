# Create sample video downloader (optional)
import cv2
import numpy as np

def create_sample_video():
    """Create a simple sample video for testing"""
    # Create black background
    height, width = 480, 640
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter('data/videos/sample_jump.mp4', fourcc, 30.0, (width, height))
    
    # Simulate person jumping (simple animation)
    for i in range(100):
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Draw simple person
        person_y = int(300 - 50 * np.sin(i * 0.2))  # Simulate jumping motion
        cv2.rectangle(frame, (300, person_y), (340, person_y + 100), (0, 255, 0), -1)
        
        out.write(frame)
    
    out.release()
    print("Sample video created: data/videos/sample_jump.mp4")

# Run this to create sample data
create_sample_video()