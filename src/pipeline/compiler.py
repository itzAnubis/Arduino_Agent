import os
import subprocess
import shutil
from typing import Dict
from . import config

def setup_arduino():
    """Verifies arduino-cli and core installation."""
    if not os.path.exists(config.ARDUINO_CLI_PATH):
        print(f"Error: {config.ARDUINO_CLI_PATH} not found.")
        return False
    
    # Check if core is installed (fast check)
    try:
        result = subprocess.run([config.ARDUINO_CLI_PATH, "core", "list"], capture_output=True, text=True)
        if "arduino:avr" not in result.stdout:
            print("Installing arduino:avr core...")
            subprocess.run([config.ARDUINO_CLI_PATH, "core", "install", "arduino:avr"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error checking/installing core: {e}")
        return False
        
    return True

def compile_arduino(code: str, sketch_id: str) -> Dict:
    """Saves and runs arduino-cli compile in a unique, persistent directory."""
    # Create valid sketch directory name (Arduino requires folder name = sketch name)
    sketch_dir_name = f"sketch_{sketch_id}"
    sketch_dir_path = os.path.join(config.SKETCHES_ROOT, sketch_dir_name)
    
    if not os.path.exists(sketch_dir_path):
        os.makedirs(sketch_dir_path)
    
    file_path = os.path.join(sketch_dir_path, f"{sketch_dir_name}.ino")
    
    with open(file_path, "w") as f:
        f.write(code)
        
    cmd = [config.ARDUINO_CLI_PATH, "compile", "--fqbn", config.FQBN, sketch_dir_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    return {
        "success": result.returncode == 0,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "sketch_path": file_path
    }
