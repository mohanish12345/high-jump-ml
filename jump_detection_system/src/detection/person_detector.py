from ultralytics import YOLO
import numpy as np
import cv2
from typing import List, Dict

class PersonDetector:
    def __init__(self, model_path="yolov8n.pt", confidence_threshold=0.5):
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence_threshold
        print(f"Loaded YOLO model: {model_path}")
        
    def detect_persons(self, frame: np.ndarray) -> List[Dict]:
        """Detect persons in frame and return bounding boxes"""
        results = self.model(frame)
        person_boxes = []
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for i, box in enumerate(boxes):
                    if box.cls == 0 and box.conf >= self.confidence_threshold:  # Person class
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        person_boxes.append({
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'confidence': float(confidence),
                            'area': int((x2-x1) * (y2-y1))
                        })
        
        # Sort by area (largest first) to get primary person
        person_boxes.sort(key=lambda x: x['area'], reverse=True)
        return person_boxes
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """Draw bounding boxes on frame"""
        output_frame = frame.copy()
        for i, det in enumerate(detections):
            x1, y1, x2, y2 = det['bbox']
            confidence = det['confidence']
            color = (0, 255, 0) if i == 0 else (0, 255, 255)  # Green for primary person
            cv2.rectangle(output_frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(output_frame, f'Person {confidence:.2f}', 
                       (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        return output_frame

# Test the detector
if __name__ == "__main__":
    import sys
    sys.path.append('../')
    from utils.frame_extractor import FrameExtractor
    
    extractor = FrameExtractor()
    frames = extractor.extract_frames("data/videos/sample_jump.mp4")
    
    detector = PersonDetector()
    detections = detector.detect_persons(frames[10])  # Test on 10th frame
    print(f"Found {len(detections)} persons")