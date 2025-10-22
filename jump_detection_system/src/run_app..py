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
    
    # Path to the UI app
    app_path = script_dir / "ui" / "jump_calculator.py"
    
    if not app_path.exists():
        print(f"Error: App file not found at {app_path}")
        # Try alternative path
        app_path = script_dir / "src" / "ui" / "jump_calculator.py"
        if not app_path.exists():
            print("Error: Cannot find jump_calculator.py")
            sys.exit(1)
    
    print(f"Launching app from: {app_path}")
    
    # Launch Streamlit app
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            str(app_path),
            "--server.port", "8501",
            "--server.address", "localhost"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error launching Streamlit app: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nApp stopped by user")
        sys.exit(0)

if __name__ == "__main__":
    main()