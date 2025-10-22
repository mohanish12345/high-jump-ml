import numpy as np
from scipy.signal import find_peaks
from typing import List, Optional, Tuple

class JumpDetector:
    def __init__(self):
        # MediaPipe pose landmark indices for feet
        self.left_heel = 29
        self.right_heel = 30
        self.left_toe = 31  
        self.right_toe = 32
        
    def extract_foot_positions(self, all_keypoints: List[Optional[np.ndarray]]) -> List[float]:
        """Extract average foot y-positions over time"""
        foot_positions = []
        
        for i, frame_keypoints in enumerate(all_keypoints):
            try:
                if (frame_keypoints is not None and 
                    len(frame_keypoints) > max([self.left_heel, self.right_heel, self.left_toe, self.right_toe])):
                    
                    # Get all foot points and average them for better accuracy
                    foot_points = []
                    
                    # Check visibility and collect foot points
                    # Heels
                    if len(frame_keypoints) > self.left_heel and frame_keypoints[self.left_heel][2] > 0.3:
                        foot_points.append(frame_keypoints[self.left_heel][1])
                    if len(frame_keypoints) > self.right_heel and frame_keypoints[self.right_heel][2] > 0.3:
                        foot_points.append(frame_keypoints[self.right_heel][1])
                    
                    # Toes  
                    if len(frame_keypoints) > self.left_toe and frame_keypoints[self.left_toe][2] > 0.3:
                        foot_points.append(frame_keypoints[self.left_toe][1])
                    if len(frame_keypoints) > self.right_toe and frame_keypoints[self.right_toe][2] > 0.3:
                        foot_points.append(frame_keypoints[self.right_toe][1])
                    
                    if foot_points:
                        avg_foot_y = np.mean(foot_points)
                        foot_positions.append(float(avg_foot_y))
                    else:
                        foot_positions.append(np.nan)
                else:
                    foot_positions.append(np.nan)
            except Exception as e:
                print(f"Error processing frame {i}: {e}")
                foot_positions.append(np.nan)
                
        return foot_positions
    
    def detect_jump_events(self, foot_positions: List[float], 
                          pixels_per_cm: float) -> Tuple[Optional[float], Optional[int], List[float]]:
        """Detect jump events and calculate height"""
        
        try:
            # Ensure we have a list to work with
            if not foot_positions:
                return None, None, []
            
            # Remove NaN values and create valid indices mapping
            valid_positions = np.array(foot_positions)
            valid_mask = ~np.isnan(valid_positions)
            valid_indices = np.where(valid_mask)[0]
            
            if len(valid_indices) < 8:  # Need minimum frames for detection
                return None, None, foot_positions
                
            # Get valid y positions
            valid_y_positions = valid_positions[valid_mask]
            
            if len(valid_y_positions) < 8:
                return None, None, foot_positions
                
            # Find the lowest point (highest jump) and highest point (standing position)
            min_y = np.min(valid_y_positions)  # Highest point in air
            max_y = np.max(valid_y_positions)  # Lowest point (standing)
            
            # Calculate jump height
            jump_height_pixels = max_y - min_y
            jump_height_cm = jump_height_pixels / pixels_per_cm
            
            # Find the frame with minimum y (peak of jump)
            min_y_index = np.argmin(valid_y_positions)
            peak_frame = int(valid_indices[min_y_index]) if len(valid_indices) > min_y_index else None
            
            # Only return valid jumps (minimum threshold to filter noise)
            if jump_height_cm > 2:  # At least 2cm jump (to filter small movements)
                return float(jump_height_cm), peak_frame, foot_positions
            else:
                return None, None, foot_positions
                
        except Exception as e:
            print(f"Error in jump detection: {e}")
            return None, None, foot_positions