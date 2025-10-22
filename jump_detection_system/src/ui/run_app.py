#!/usr/bin/env python3
"""
Streamlit App Launcher for Jump Height Calculator
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    # Get the directory of this script
    script_dir = Path(__file__).parent.absolute()
    
    # Path to the main app
    app_path = script_dir / "jump_calculator.py"
    
    if not app_path.exists():
        print(f"Error: App file not found at {app_path}")
        sys.exit(1)
    
    # Launch Streamlit app
    try:
        subprocess.run([
            "streamlit", "run", 
            str(app_path),
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error launching Streamlit app: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nApp stopped by user")
        sys.exit(0)

if __name__ == "__main__":
    main()