#!/usr/bin/env python3
import os
import sys
import webbrowser
import time
import subprocess
import signal
import venv

def get_venv_path():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(script_dir, 'venv')

def setup_venv():
    venv_path = get_venv_path()
    
    # Create virtual environment if it doesn't exist
    if not os.path.exists(venv_path):
        print("Creating virtual environment...")
        venv.create(venv_path, with_pip=True)
    
    # Get the pip executable path
    if sys.platform == 'win32':
        pip_path = os.path.join(venv_path, 'Scripts', 'pip')
        python_path = os.path.join(venv_path, 'Scripts', 'python')
    else:
        pip_path = os.path.join(venv_path, 'bin', 'pip')
        python_path = os.path.join(venv_path, 'bin', 'python')
    
    # Check if Flask is installed in the venv
    check_flask = subprocess.run([python_path, '-c', 'import flask'], 
                                capture_output=True)
    
    if check_flask.returncode != 0:
        print("Installing Flask in virtual environment...")
        subprocess.check_call([pip_path, 'install', 'flask'])
        print("Flask installed successfully!")
    
    return python_path

def start_server():
    # Setup virtual environment and get python path
    python_path = setup_venv()
    
    print("Starting Spoiler Thumbnail Manager...")
    print("Server will be available at http://localhost:8080")
    print("Press Ctrl+C to stop the server")
    
    # Get the directory of this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.join(script_dir, 'app.py')
    
    # Start Flask app using venv python
    process = subprocess.Popen([python_path, app_path])
    
    # Wait a moment for server to start
    time.sleep(2)
    
    # Open browser
    webbrowser.open('http://localhost:8080')
    
    try:
        # Keep the script running
        process.wait()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        process.terminate()
        sys.exit(0)

if __name__ == '__main__':
    start_server()