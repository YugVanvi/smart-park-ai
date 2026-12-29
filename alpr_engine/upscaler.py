import cv2
import numpy as np
import torch
from PIL import Image
from super_image import EdsrModel, ImageLoader

from .config import MODEL_NAME, UPSCALE_SCALE

# Initialize the upscaler model once on import
device = 'cuda' if torch.cuda.is_available() else 'cpu'

def get_device_name():
    if device == 'cuda' and torch.cuda.is_available():
        try:
            return torch.cuda.get_device_name(0)
        except Exception:
            return "NVIDIA CUDA GPU"
    return "CPU"

print(f"\n[INFO] Powering up {get_device_name()} for AI Upscaling...")
upscaler = None

try:
    # Attempt loading onto PyTorch's selected device
    upscaler = EdsrModel.from_pretrained(MODEL_NAME, scale=UPSCALE_SCALE).to(device)
    
    print(f"[INFO] Verifying {device.upper()} kernel compatibility...")
    with torch.no_grad():
        dummy_inputs = torch.zeros(1, 3, 16, 16).to(device)
        _ = upscaler(dummy_inputs)
        
    print(f"[INFO] EDSR Neural Network successfully loaded onto {get_device_name()}!")
except Exception as e:
    print(f"[WARN] GPU initialization/execution failed: {e}")
    print("[INFO] Initiating automatic fallback to CPU...")
    try:
        upscaler = EdsrModel.from_pretrained(MODEL_NAME, scale=UPSCALE_SCALE).to('cpu')
        device = 'cpu'
        print("[INFO] EDSR Neural Network successfully loaded onto CPU!")
    except Exception as cpu_e:
        print(f"[ERROR] Critical failure! Failed to load model on CPU: {cpu_e}")
        upscaler = None
        device = 'cpu'

def upscale_image(target_frame):
    """
    Upscale target_frame (BGR OpenCV array) by 4x using the loaded EDSR model.
    Falls back to bicubic interpolation if the neural network failed to load.
    """
    global upscaler, device
    if target_frame is None:
        return None
        
    if upscaler is not None:
        try:
            # Convert OpenCV BGR to RGB PIL Image
            frame_rgb = cv2.cvtColor(target_frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(frame_rgb)
            
            # Push image tensor to PyTorch device and process
            inputs = ImageLoader.load_image(pil_img).to(device)
            with torch.no_grad():
                preds = upscaler(inputs)
            
            # Convert PyTorch float tensor back to OpenCV numpy array
            preds_np = preds.squeeze(0).permute(1, 2, 0).cpu().numpy()
            preds_np = np.clip(preds_np * 255.0, 0, 255).astype(np.uint8)
            upscaled_frame = cv2.cvtColor(preds_np, cv2.COLOR_RGB2BGR)
            return upscaled_frame
        except Exception as e:
            print(f"[WARN] AI Upscaling encountered an error: {e}. Falling back to standard resize.")
            
    # Fallback to standard math upscale if model is missing or fails
    return cv2.resize(target_frame, None, fx=4.0, fy=4.0, interpolation=cv2.INTER_CUBIC)
