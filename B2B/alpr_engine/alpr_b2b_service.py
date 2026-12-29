import sys
import os

# Add root directory to sys.path to connect with core alpr_engine
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from alpr_engine.upscaler import PyTorchUpscaler
from alpr_engine.ocr import PlateRecognizer
from alpr_engine.motion import MotionDetector
from alpr_engine.api_client import SmartParkAPIClient
from alpr_engine.config import load_config

class B2BALPREngineService:
    """B2B Enterprise ALPR Service connecting core AI upscaler, OCR, and motion detection."""

    def __init__(self):
        self.config = load_config()
        self.upscaler = PyTorchUpscaler()
        self.ocr = PlateRecognizer()
        self.motion_detector = MotionDetector()
        self.api_client = SmartParkAPIClient()

    def process_frame(self, frame):
        """Runs B2B AI Super-Resolution, OCR, and API posting pipeline."""
        upscaled, _ = self.upscaler.upscale(frame)
        plate_text, clean_plate, state = self.ocr.extract_plate_text(upscaled)

        if clean_plate:
            print(f"[B2B ALPR AI SERVICE] Detected Plate: '{clean_plate}' (State: {state})")
            resp = self.api_client.send_detection(clean_plate)
            return {
                "plate": clean_plate,
                "state": state,
                "api_response": resp
            }
        return None

if __name__ == "__main__":
    service = B2BALPREngineService()
    print("✨ B2B ALPR AI Super-Resolution & OCR Pipeline Connected!")
