import cv2
import time
import threading
import numpy as np

# Import modular ALPR components
import alpr_engine.api_client as api_client
from alpr_engine.config import STREAM_URL, MOTION_COOLDOWN, MOTION_THRESHOLD_AREA
from alpr_engine.stream import MjpegStreamReader
from alpr_engine.upscaler import upscale_image, get_device_name
from alpr_engine.ocr import perform_ocr

# --- MULTI-THREADING AND HUD STATE ---
is_processing = False
upscaled_frame_to_show = None
hud_status = "STANDBY"
hud_color = (0, 255, 0)
hud_expiry = 0.0
state_lock = threading.Lock()

def set_hud_status(status, color, duration=0):
    """
    Thread-safe helper to set the HUD overlay message, color, and optional expiration.
    """
    global hud_status, hud_color, hud_expiry
    with state_lock:
        hud_status = status
        hud_color = color
        if duration > 0:
            hud_expiry = time.time() + duration
        else:
            hud_expiry = 0.0

def background_scan_thread(frame_to_process):
    """
    Asynchronous worker thread running the super-resolution, OCR, and API sync pipeline.
    This keeps the main UI loop running at full speed without freezing.
    """
    global is_processing, upscaled_frame_to_show
    try:
        dev_label = get_device_name()
        set_hud_status(f"AI UPSCALING ({dev_label})...", (0, 165, 255))  # Orange-yellow
        
        # 1. Run 4x Super Resolution upscaling
        upscaled = upscale_image(frame_to_process)
        if upscaled is not None:
            # Save the clean capture for OCR archiving
            cv2.imwrite("upscaled_capture.png", upscaled)
            
            # Prepare an upscaled image with layout overlay (to display safely on main thread)
            upscaled_display = upscaled.copy()
            cv2.putText(upscaled_display, f"{dev_label} | 4x DEEP LEARNING SUPER RESOLUTION", (20, 45), 
                        cv2.FONT_HERSHEY_DUPLEX, 0.85, (0, 255, 0), 2)
            
            with state_lock:
                upscaled_frame_to_show = upscaled_display
                
        set_hud_status("TESSERACT OCR RUNNING...", (255, 0, 255))  # Magenta
        
        # 2. Run OCR extraction & plate formatting
        plate_text, state_tag = perform_ocr(upscaled)
        
        if plate_text and state_tag != "Read Error":
            set_hud_status("SYNCING PORTAL BACKEND...", (255, 255, 0))  # Cyan/Yellow
            
            # 3. Synchronize with local Flask server or handle offline assignment
            success, building_name, slot_id, acc_type, msg = api_client.sync_detection(state_tag, plate_text)
            
            # Display status on HUD based on slot assignment
            if building_name:
                spot_info = f"Spot: {slot_id}" if slot_id else "Spot Assigned"
                status_text = f"GRANTED: {plate_text} ({building_name} - {spot_info})"
                set_hud_status(status_text, (0, 255, 0), duration=5)  # Emerald Green
            else:
                status_text = f"FULL: {plate_text} (Access Denied)"
                set_hud_status(status_text, (0, 0, 255), duration=5)  # Red
        else:
            set_hud_status("SCAN FAILED: NO PLATE FOUND", (0, 0, 255), duration=4)  # Red
            
    except Exception as e:
        print(f"[ERROR] Background scan exception: {e}")
        set_hud_status("SCAN ERROR", (0, 0, 255), duration=4)  # Red
    finally:
        with state_lock:
            is_processing = False

# --- MAIN RUNNER INITIALIZATION ---
# Initialize the stream reader
reader = MjpegStreamReader(STREAM_URL)

print("\n--- SYSTEM READY ---")
print("Camera active! Controls:")
print("[ c ] - Scan a license plate")
print("[ x ] - Simulate a car leaving a slot")
print("[ q ] - Quit\n")

# Make the video window standard size
cv2.namedWindow('Main Gate ALPR', cv2.WINDOW_AUTOSIZE)

fps_start_time = time.time()
fps_counter = 0
fps_display = "0"

# Motion detection state tracking
prev_gray = None
last_trigger_time = 0

while True:
    # 1. Capture the latest camera stream frame
    frame = reader.read_frame()
    if frame is None:
        continue
        
    # Save a clean copy of the frame for processing (avoids drawing HUD artifacts into the AI models)
    frame_clean = frame.copy()
    
    # 2. Track stream performance (FPS)
    fps_counter += 1
    if (time.time() - fps_start_time) > 1.0:
        fps_display = str(fps_counter)
        fps_counter = 0
        fps_start_time = time.time()
        
    # 3. Read current thread-safe HUD states
    with state_lock:
        current_time = time.time()
        # Reset HUD message to standby after the duration expires
        if hud_expiry > 0.0 and current_time > hud_expiry:
            hud_status = "STANDBY"
            hud_color = (0, 255, 0)
            hud_expiry = 0.0
            
        current_status = hud_status
        current_color = hud_color
        new_upscaled = upscaled_frame_to_show
        upscaled_frame_to_show = None  # Consume frame
        
    # 4. Display the upscale window on the main thread safely if a new frame is ready
    dev_name = get_device_name()
    if new_upscaled is not None:
        cv2.namedWindow(f'{dev_name} EDSR AI Upscale', cv2.WINDOW_NORMAL)
        cv2.imshow(f'{dev_name} EDSR AI Upscale', new_upscaled)
        
    # 5. Draw HUD graphics on the live camera window
    font_scale = max(0.35, frame.shape[1] / 640.0 * 0.85)
    thickness = max(1, int(frame.shape[1] / 320))
    text_y = max(20, int(frame.shape[0] * 0.12))
    
    cv2.putText(frame, f"{dev_name} {current_status} | FPS: {fps_display}", (10, text_y), 
                cv2.FONT_HERSHEY_DUPLEX, font_scale, current_color, thickness)
                
    # 6. Run automated motion detection (Auto-Gate trigger)
    gray = cv2.cvtColor(frame_clean, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (21, 21), 0)
    
    if prev_gray is None:
        prev_gray = gray.copy().astype("float")
    else:
        cv2.accumulateWeighted(gray, prev_gray, 0.5)
        
    frame_delta = cv2.absdiff(cv2.convertScaleAbs(prev_gray), gray)
    thresh_delta = cv2.threshold(frame_delta, 25, 255, cv2.THRESH_BINARY)[1]
    thresh_delta = cv2.dilate(thresh_delta, None, iterations=2)
    
    contours, _ = cv2.findContours(thresh_delta.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    motion_detected = False
    for c in contours:
        if cv2.contourArea(c) > MOTION_THRESHOLD_AREA:
            motion_detected = True
            x, y, w, h = cv2.boundingRect(c)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
            break
            
    if motion_detected:
        cv2.putText(frame, "CAR DETECTED - SCANNING...", (10, frame.shape[0] - 20), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 0, 255), 2)
        
        # Check cooldown and trigger automatic scan on background thread
        with state_lock:
            can_trigger = not is_processing
            
        if can_trigger and (time.time() - last_trigger_time > MOTION_COOLDOWN):
            print("\n🚨 Motion detected! Auto-triggering ALPR scan on background thread...")
            last_trigger_time = time.time()
            with state_lock:
                is_processing = True
            threading.Thread(target=background_scan_thread, args=(frame_clean.copy(),), daemon=True).start()
            
    # Show main camera stream window
    cv2.imshow('Main Gate ALPR', frame)
    
    # 7. Listen for user keys (processed instantly)
    key = cv2.waitKey(1) & 0xFF
    
    if key == ord('q'):
        print("Quitting.")
        break
        
    elif key == ord('c'):
        with state_lock:
            can_trigger = not is_processing
            
        if can_trigger:
            print("\n📷 Manual Scan requested on background thread...")
            with state_lock:
                is_processing = True
            threading.Thread(target=background_scan_thread, args=(frame_clean.copy(),), daemon=True).start()
        else:
            print("\n⚠️ Scan already in progress. Please wait.")
            
    elif key == ord('x'):
        api_client.release_slot()

cv2.destroyAllWindows()
