# Create visualization utilities
import matplotlib.pyplot as plt

def visualize_jump_trajectory(foot_positions: List[float], peak_frame: int = None):
    """Create visualization of jump trajectory"""
    plt.figure(figsize=(12, 6))
    
    # Plot foot positions
    valid_positions = [pos for pos in foot_positions if not np.isnan(pos)]
    valid_indices = [i for i, pos in enumerate(foot_positions) if not np.isnan(pos)]
    
    plt.plot(valid_indices, valid_positions, 'b-', linewidth=2, label='Foot Position')
    
    if peak_frame is not None and peak_frame < len(foot_positions):
        peak_y = foot_positions[peak_frame]
        plt.plot(peak_frame, peak_y, 'ro', markersize=10, label=f'Peak Jump (frame {peak_frame})')
    
    plt.xlabel('Frame Number')
    plt.ylabel('Foot Y Position (pixels)')
    plt.title('Jump Trajectory Analysis')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.gca().invert_yaxis()  # Lower y = higher position
    
    plt.tight_layout()
    plt.savefig('data/output/jump_trajectory.png')
    plt.show()

# Call this after jump detection
# visualize_jump_trajectory(foot_positions, peak_frame)