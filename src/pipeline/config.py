import os

# Paths
ARDUINO_CLI_PATH = "./bin/arduino-cli"
SKETCH_DIR = "sketch_build" # Deprecated/fallback
SKETCH_FILE = "sketch_build.ino" # Deprecated/fallback
SKETCHES_ROOT = ".sketches"
DATASET_SUCCESS = ".dataset/dataset_success.json"
DATASET_FAILED = ".dataset/dataset_failed.json"

# Ensure directories exist
os.makedirs(SKETCHES_ROOT, exist_ok=True)
os.makedirs(".dataset", exist_ok=True)

# Arduino
FQBN = "arduino:avr:uno"

# LLM
DEFAULT_MODEL = "gemini-2.5-pro"

def load_api_key():
    """Ensures GOOGLE_API_KEY is in environment."""
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        # Attempt to load from .env manually if not in env
        try:
            with open(".env", "r") as f:
                for line in f:
                    if line.startswith("GOOGLE_API_KEY="):
                        api_key = line.strip().split("=", 1)[1]
                        os.environ["GOOGLE_API_KEY"] = api_key
                        break
        except Exception:
            pass
            
    if not os.environ.get("GOOGLE_API_KEY"):
        raise EnvironmentError("GOOGLE_API_KEY not found in environment or .env file.")
