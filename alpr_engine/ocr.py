import os
import re
import cv2
import pytesseract
from .config import TESSERACT_CMD

# Ensure Tesseract path is set when running on Windows
if os.name == 'nt':
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

def preprocess_image(upscaled_frame):
    """
    Apply OpenCV preprocessing filters to optimize image for Tesseract OCR.
    - Grayscale
    - 3x3 Gaussian Blur
    - OTSU Thresholding
    - Resize to 640x480 (sweet-spot for Tesseract PSM 4)
    """
    if upscaled_frame is None:
        return None
        
    # Convert to grayscale
    gray = cv2.cvtColor(upscaled_frame, cv2.COLOR_BGR2GRAY)
    
    # Apply light Gaussian 3x3 blur (ideal for smoothing upscaled shapes)
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    
    # Apply global OTSU thresholding (makes background solid black, text white)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Resize to the benchmark sweet-spot for Tesseract PSM 4
    tess_input = cv2.resize(thresh, (640, 480), interpolation=cv2.INTER_AREA)
    
    # Save the thresholded debug image to the hard drive so we can inspect Tesseract's view
    cv2.imwrite("thresh_capture.png", tess_input)
    
    return tess_input

def parse_plate_text(text):
    """
    Search for Indian license plate patterns (State-District-Series-Number) and
    auto-correct common Tesseract OCR misreads (e.g. Q/O -> 0, I/L -> 1, Z -> 2).
    """
    raw_clean = text.strip()
    print(f"[OCR] Raw Tesseract Output:\n'{raw_clean}'\n")
    
    # Search for Indian license plate patterns
    plate_pattern = r'[A-Z]{2}\s?[0-9IO]{1,2}\s?[A-Z]{1,2}\s?[A-Z0-9]{4}'
    match = re.search(plate_pattern, text.upper())
    
    cleaned_plate = ""
    state_tag = "Unknown"
    
    if match:
        extracted = match.group(0)
        # Remove any internal whitespace
        extracted = re.sub(r'\s+', '', extracted)
        
        # Parse and auto-correct common Tesseract OCR misreads
        parts = re.match(r'^([A-Z]{2})([0-9A-Z]{1,2})([A-Z]{1,2})([A-Z0-9]{4})$', extracted)
        if parts:
            state = parts.group(1)
            district = parts.group(2)
            series = parts.group(3)
            num = parts.group(4)
            
            # Correct District digits
            district_corr = ""
            for c in district:
                if c in ['I', 'L']: district_corr += '1'
                elif c in ['O', 'Q', 'D']: district_corr += '0'
                elif c.isdigit(): district_corr += c
                else: district_corr += '0'
                
            # Correct Number digits
            num_corr = ""
            for c in num:
                if c in ['O', 'Q', 'D']: num_corr += '0'
                elif c in ['I', 'L']: num_corr += '1'
                elif c == 'Z': num_corr += '2'
                elif c == 'S': num_corr += '5'
                elif c == 'B': num_corr += '8'
                elif c == 'G': num_corr += '6'
                elif c.isdigit(): num_corr += c
                else: num_corr += '0'
                
            cleaned_plate = f"{state}{district_corr}{series}{num_corr}"
            print(f"[OCR] [SUCCESS] Auto-Extracted & Corrected License Plate: '{cleaned_plate}' (Raw Extracted: '{extracted}')")
    else:
        # Fallback to standard clean up of all characters if no exact format matches
        cleaned_plate = re.sub(r'[^A-Z0-9]', '', text.upper())
        print(f"[OCR] Cleaned Output (Fallback): '{cleaned_plate}'")
        
    # Determine state tag
    if "GJ" in cleaned_plate:
        state_tag = "Gujarat (Local)"
    elif "MH" in cleaned_plate:
        state_tag = "Maharashtra (Out-of-State)"
    elif "RJ" in cleaned_plate:
        state_tag = "Rajasthan (Out-of-State)"
    else:
        if len(cleaned_plate) > 3:
            state_tag = "Unrecognized State"
        else:
            state_tag = "Read Error"
            
    return cleaned_plate, state_tag

def perform_ocr(upscaled_frame):
    """
    Run the full OCR pipeline: Preprocess frame, invoke Tesseract, and parse text.
    """
    tess_input = preprocess_image(upscaled_frame)
    if tess_input is None:
        return "", "Read Error"
        
    # Tell Tesseract to treat the image as a single column of variable sizes (--psm 4)
    extracted_text = pytesseract.image_to_string(tess_input, config='--psm 4')
    return parse_plate_text(extracted_text)
