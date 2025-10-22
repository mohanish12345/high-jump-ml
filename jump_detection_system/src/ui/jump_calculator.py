import sys
import os
from pathlib import Path

# Get the absolute path of the src directory
current_dir = Path(__file__).resolve().parent
src_dir = current_dir.parent

# Add src directory to Python path
sys.path.insert(0, str(src_dir))

try:
    from utils.frame_extractor import FrameExtractor
    from detection.person_detector import PersonDetector
    from detection.pose_estimator import PoseEstimator
    from utils.height_calibrator import HeightCalibrator
    from detection.jump_detector import JumpDetector
except ImportError as e:
    print(f"Import error: {e}")
    # Fallback imports - you might need to adjust these paths
    sys.path.insert(0, str(src_dir / "utils"))
    sys.path.insert(0, str(src_dir / "detection"))
    
    from frame_extractor import FrameExtractor
    from person_detector import PersonDetector
    from pose_estimator import PoseEstimator
    from height_calibrator import HeightCalibrator
    from jump_detector import JumpDetector

# Set page configuration
st.set_page_config(
    page_title="Jump Height Calculator",
    page_icon="🏃‍♂️",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        text-align: center;
        color: #1E88E5;
        padding: 20px 0;
    }
    .stProgress > div > div > div > div {
        background-color: #1E88E5;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin: 10px 0;
    }
    .success-card {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
    }
    .warning-card {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
    }
    </style>
""", unsafe_allow_html=True)

def main():
    st.markdown("<h1 class='main-header'>🏃‍♂️ Jump Height Calculator</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #666;'>Analyze vertical jump videos and measure jump height</p>", unsafe_allow_html=True)
    
    # Create tabs for different sections
    tab1, tab2, tab3 = st.tabs(["🏠 Home", "📊 Analysis", "ℹ️ About"])
    
    with tab1:
        home_page()
    
    with tab2:
        analysis_page()
    
    with tab3:
        about_page()

def home_page():
    st.header("Welcome to Jump Height Calculator")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 How it works:")
        st.markdown("""
        1. **Upload** a video of someone jumping
        2. **Calibrate** using a reference object or person height
        3. **Analyze** the video to detect the jump
        4. **Get** accurate jump height measurement
        """)
        
        st.subheader("🎯 Features:")
        st.markdown("""
        - 🔍 Person detection and tracking
        - 📏 Pose estimation for accurate measurement
        - 📊 Jump trajectory visualization
        - 📱 Mobile-friendly interface
        """)
    
    with col2:
        st.subheader("🎥 Recommended Video Setup:")
        st.markdown("""
        - Record in **portrait orientation**
        - Keep the person **centered** in frame
        - Ensure **good lighting**
        - Record at **30fps or higher**
        - Include a **reference object** or know the person's height
        """)
        
        # Display sample image or video
        st.info("Upload a video file to get started!")

def analysis_page():
    st.header("Video Analysis")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Upload Jump Video", 
        type=['mp4', 'mov', 'avi'],
        help="Upload a video file of the jump (MP4, MOV, or AVI format)"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        tfile = tempfile.NamedTemporaryFile(delete=False)
        tfile.write(uploaded_file.read())
        video_path = tfile.name
        
        try:
            # Display video info
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Video Preview")
                st.video(uploaded_file)
            
            with col2:
                st.subheader("Analysis Settings")
                
                # Calibration method selection
                calibration_method = st.radio(
                    "Calibration Method",
                    ["Reference Person Height", "Reference Object", "Auto-calibration"],
                    help="Choose how to calibrate the measurement"
                )
                
                if calibration_method == "Reference Person Height":
                    person_height = st.number_input(
                        "Person Height (cm)", 
                        min_value=100, 
                        max_value=250, 
                        value=170,
                        help="Enter the height of the person jumping"
                    )
                    st.info(f"Using person height: {person_height} cm for calibration")
                    
                elif calibration_method == "Reference Object":
                    ref_height = st.number_input(
                        "Reference Object Height (cm)", 
                        min_value=10, 
                        max_value=300, 
                        value=170,
                        help="Height of reference object in the video"
                    )
                    st.warning("Manual bounding box selection coming soon! For now, using auto-calibration.")
                    person_height = ref_height  # Fallback
                    
                else:
                    person_height = 170
                    st.info("Using default calibration (170cm person at 2m distance)")
            
            # Analysis button
            if st.button("🚀 Analyze Jump", type="primary", use_container_width=True):
                with st.spinner("Analyzing video... This may take a few moments"):
                    results = analyze_jump_video(video_path, person_height)
                
                # Display results
                display_results(results)
                
        except Exception as e:
            st.error(f"Error processing video: {str(e)}")
            st.info("Please try uploading a different video file.")
        finally:
            # Clean up temporary file
            try:
                os.unlink(video_path)
            except:
                pass

def analyze_jump_video(video_path, reference_height_cm):
    """Analyze jump video and return results"""
    
    # Initialize components
    frame_extractor = FrameExtractor()
    person_detector = PersonDetector()
    pose_estimator = PoseEstimator()
    height_calibrator = HeightCalibrator()
    jump_detector = JumpDetector()
    
    # Extract frames
    frames = frame_extractor.extract_frames(video_path, target_fps=15)  # Lower FPS for faster processing
    
    # Progress bar
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Detect persons
    status_text.text("Detecting persons in frames...")
    all_detections = []
    for i, frame in enumerate(frames):
        detections = person_detector.detect_persons(frame)
        all_detections.append(detections)
        progress_bar.progress(int(30 * i / len(frames)))
    
    # Estimate poses
    status_text.text("Estimating poses...")
    primary_person_poses = []
    for i, (frame, detections) in enumerate(zip(frames, all_detections)):
        if detections and len(detections) > 0:
            keypoints = pose_estimator.estimate_pose(frame)
            primary_person_poses.append(keypoints)
        else:
            primary_person_poses.append(None)
        progress_bar.progress(30 + int(40 * i / len(frames)))
    
    # Calibrate height
    status_text.text("Calibrating measurement...")
    frame_height = frames[0].shape[0] if frames else 480
    pixels_per_cm = height_calibrator.calibrate_with_assumptions(
        frame_height, estimated_subject_height_cm=reference_height_cm)
    
    # Detect jump
    status_text.text("Detecting jump events...")
    foot_positions = jump_detector.extract_foot_positions(primary_person_poses)
    jump_height_cm, peak_frame, _ = jump_detector.detect_jump_events(
        foot_positions, pixels_per_cm)
    progress_bar.progress(100)
    
    # Prepare results
    results = {
        'jump_height_cm': jump_height_cm,
        'peak_frame': peak_frame,
        'total_frames': len(frames),
        'calibration_pixels_per_cm': pixels_per_cm,
        'foot_positions': foot_positions,
        'success': jump_height_cm is not None,
        'reference_height': reference_height_cm
    }
    
    status_text.empty()
    return results

def display_results(results):
    """Display analysis results in a visually appealing way"""
    
    st.header("Analysis Results")
    
    if results['success']:
        # Success case
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card success-card">
                <h2>📏</h2>
                <h3>{results['jump_height_cm']:.1f} cm</h3>
                <p>Jump Height</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h2>🎬</h2>
                <h3>{results['total_frames']}</h3>
                <p>Frames Analyzed</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h2>📊</h2>
                <h3>{results['calibration_pixels_per_cm']:.1f}</h3>
                <p>Pixels per cm</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Jump trajectory visualization
        st.subheader("Jump Trajectory")
        fig = create_trajectory_plot(results['foot_positions'], results['peak_frame'])
        st.plotly_chart(fig, use_container_width=True)
        
        # Performance metrics
        st.subheader("Performance Insights")
        col1, col2 = st.columns(2)
        
        with col1:
            jump_category = categorize_jump(results['jump_height_cm'])
            st.metric("Jump Category", jump_category)
        
        with col2:
            st.metric("Reference Height", f"{results['reference_height']} cm")
        
        # Recommendations
        st.subheader("Recommendations")
        recommendations = get_jump_recommendations(results['jump_height_cm'])
        for rec in recommendations:
            st.info(rec)
            
    else:
        # No jump detected
        st.markdown("""
        <div class="metric-card warning-card">
            <h2>⚠️</h2>
            <h3>No Jump Detected</h3>
            <p>Could not detect a clear jump in the video</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.subheader("Troubleshooting Tips:")
        st.markdown("""
        - Ensure the person is clearly visible throughout the jump
        - Check that the video quality is good
        - Make sure the person actually jumps (not just movement)
        - Try a different calibration method
        - Record from a better angle (side view is ideal)
        """)

def create_trajectory_plot(foot_positions, peak_frame):
    """Create interactive trajectory plot"""
    
    # Prepare data
    valid_positions = []
    valid_indices = []
    
    for i, pos in enumerate(foot_positions):
        if not np.isnan(pos):
            valid_positions.append(pos)
            valid_indices.append(i)
    
    if not valid_positions:
        return go.Figure()
    
    # Create figure
    fig = go.Figure()
    
    # Add trajectory line
    fig.add_trace(go.Scatter(
        x=valid_indices,
        y=valid_positions,
        mode='lines',
        name='Foot Position',
        line=dict(color='#1E88E5', width=3)
    ))
    
    # Mark peak if found
    if peak_frame is not None and peak_frame < len(foot_positions):
        peak_y = foot_positions[peak_frame]
        if not np.isnan(peak_y):
            fig.add_trace(go.Scatter(
                x=[peak_frame],
                y=[peak_y],
                mode='markers',
                name='Jump Peak',
                marker=dict(color='red', size=12, symbol='star')
            ))
    
    # Update layout
    fig.update_layout(
        title="Jump Trajectory Analysis",
        xaxis_title="Frame Number",
        yaxis_title="Foot Position (pixels)",
        yaxis=dict(autorange="reversed"),  # Lower values = higher jumps
        hovermode='x unified',
        height=400
    )
    
    return fig

def categorize_jump(height_cm):
    """Categorize jump height"""
    if height_cm >= 60:
        return "Excellent 🏆"
    elif height_cm >= 45:
        return "Good 👍"
    elif height_cm >= 30:
        return "Average 👌"
    elif height_cm >= 15:
        return "Below Average 📉"
    else:
        return "Low 📊"

def get_jump_recommendations(height_cm):
    """Get recommendations based on jump height"""
    recommendations = []
    
    if height_cm < 20:
        recommendations.append("Focus on improving your vertical jump with plyometric exercises")
        recommendations.append("Work on ankle mobility and calf strength")
    elif height_cm < 40:
        recommendations.append("Good foundation! Try jump training programs to improve further")
        recommendations.append("Add box jumps and depth jumps to your routine")
    elif height_cm < 60:
        recommendations.append("Great jump height! Maintain with regular training")
        recommendations.append("Focus on jump consistency and landing technique")
    else:
        recommendations.append("Outstanding jump ability! Consider sport-specific training")
        recommendations.append("Work on explosive power maintenance")
    
    recommendations.append("Always warm up properly before jumping exercises")
    recommendations.append("Focus on proper landing technique to prevent injuries")
    
    return recommendations

def about_page():
    st.header("About Jump Height Calculator")
    
    st.subheader("🎯 Purpose")
    st.markdown("""
    This application helps athletes, coaches, and fitness enthusiasts measure vertical jump height 
    accurately using just a smartphone video. It combines computer vision and machine learning 
    techniques to provide reliable measurements.
    """)
    
    st.subheader("🔬 Technology Stack")
    st.markdown("""
    - **Computer Vision**: OpenCV for video processing
    - **Object Detection**: YOLOv8 for person detection
    - **Pose Estimation**: MediaPipe BlazePose
    - **Web Interface**: Streamlit for interactive UI
    - **Data Visualization**: Plotly for interactive charts
    """)
    
    st.subheader("📋 How to Get Accurate Results")
    st.markdown("""
    1. **Video Quality**: Record in good lighting at 30fps or higher
    2. **Camera Position**: Side view is ideal for accurate measurement
    3. **Subject Position**: Keep the person centered and in frame
    4. **Calibration**: Provide accurate reference height for best results
    5. **Full Jump**: Capture the complete jump from takeoff to landing
    """)
    
    st.subheader("⚠️ Limitations")
    st.markdown("""
    - Accuracy depends on video quality and camera angle
    - Works best with single person in frame
    - Requires clear view of feet for accurate measurement
    - May not work well with very fast movements or poor lighting
    """)
    
    st.subheader("👨‍💻 Development")
    st.markdown("""
    This is an open-source project. Feel free to contribute or report issues on GitHub.
    For research purposes, the system can be extended with additional features like:
    - Deepfake detection
    - Multiple person tracking
    - Advanced biomechanical analysis
    - Integration with fitness tracking systems
    """)

if __name__ == "__main__":
    main()