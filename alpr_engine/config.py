import os
import json
import socket

# Locate config directory relative to repository root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS_PATH = os.path.join(BASE_DIR, "config", "settings.json")

# Default fallback values in case settings file is missing or corrupted
DEFAULT_SETTINGS = {
    "server": {
        "base_url": "http://127.0.0.1:5000",
        "alpr_detect_api": "http://127.0.0.1:5000/api/alpr/detect",
        "alpr_release_api": "http://127.0.0.1:5000/api/alpr/release",
        "stream_url": "http://127.0.0.1:5000/video_feed"
    },
    "camera": {
        "default_ip": "10.113.98.211",
        "socket_timeout_seconds": 10.0
    },
    "alpr": {
        "tesseract_cmd_windows": r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        "motion_cooldown_seconds": 8,
        "motion_threshold_area": 10000
    },
    "upscaler": {
        "model_name": "eugenesiow/edsr-base",
        "scale_factor": 4
    }
}

settings = DEFAULT_SETTINGS
if os.path.exists(SETTINGS_PATH):
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            user_settings = json.load(f)
            # Merge loaded settings over defaults
            for section, values in user_settings.items():
                if section in settings and isinstance(values, dict):
                    settings[section].update(values)
                else:
                    settings[section] = values
    except Exception as e:
        print(f"[CONFIG WARN] Could not parse settings.json ({e}), using default configuration.")

# Expose configuration constants (maintaining backward-compatible names)
IP_ADDRESS = os.environ.get("CAMERA_IP", settings["camera"]["default_ip"])
STREAM_URL = os.environ.get("STREAM_URL", settings["server"]["stream_url"])
TESSERACT_CMD = os.environ.get("TESSERACT_CMD", settings["alpr"]["tesseract_cmd_windows"])
FLASK_API_URL = os.environ.get("FLASK_API_URL", settings["server"]["alpr_detect_api"])
FLASK_RELEASE_API_URL = os.environ.get("FLASK_RELEASE_API_URL", settings["server"]["alpr_release_api"])

MOTION_COOLDOWN = int(os.environ.get("MOTION_COOLDOWN", settings["alpr"]["motion_cooldown_seconds"]))
MOTION_THRESHOLD_AREA = int(os.environ.get("MOTION_THRESHOLD_AREA", settings["alpr"]["motion_threshold_area"]))

MODEL_NAME = settings["upscaler"]["model_name"]
UPSCALE_SCALE = int(settings["upscaler"]["scale_factor"])

# Network socket timeout
socket_timeout = float(settings["camera"]["socket_timeout_seconds"])
socket.setdefaulttimeout(socket_timeout)
