# 🔍 SmartPark AI - ALPR & Computer Vision Rules

This document specifies the parameters, thresholds, and correction mappings for the Edge ALPR engine (`alpr_system.py` and `alpr_engine/`).

---

## 1. Camera Stream Acquisition & Proxy
- **Default IP**: `10.113.98.211:81/stream`
- **Proxy Stream Endpoint**: `http://127.0.0.1:5000/video_feed`
- **Network Socket Timeout**: `10.0` seconds enforced in `alpr_engine/config.py` via `socket.setdefaulttimeout(10.0)`.

---

## 2. Automated Motion Detection (Auto-Gate)
- **Background Model**: `cv2.accumulateWeighted(gray, prev_gray, 0.5)`
- **Frame Differencing**: `cv2.absdiff(cv2.convertScaleAbs(prev_gray), gray)`
- **Binarization & Dilation**: Threshold value `25`, `2` dilation iterations.
- **Contour Area Threshold**: `MOTION_THRESHOLD_AREA = 10000` px.
- **Cooldown**: `MOTION_COOLDOWN = 8` seconds between automatic scans.

---

## 3. JIT AI Super-Resolution (EDSR)
- **Model**: PyTorch `super_image` EDSR (Enhanced Deep Residual Networks).
- **Scale Factor**: 400% (4x upscale).
- **Device Allocation**: GPU CUDA (`sm_120` NVIDIA Blackwell / RTX) with automatic CPU fallback.
- **Artifact Image**: Saved to `upscaled_capture.png`.

---

## 4. Benchmark Preprocessing & OCR
- **Preprocess Flow**:
  1. Grayscale conversion (`cv2.COLOR_BGR2GRAY`).
  2. 3x3 Gaussian Blur (`cv2.GaussianBlur(gray, (3, 3), 0)`).
  3. Global OTSU Thresholding (`cv2.THRESH_BINARY + cv2.THRESH_OTSU`).
  4. Resize to 640x480 pixels (Tesseract sweet-spot).
  5. Saved to `thresh_capture.png`.
- **Tesseract Config**: `--psm 4` (Single column of variable size text).
- **Plate Pattern Matching**: `r'[A-Z]{2}\s?[0-9IO]{1,2}\s?[A-Z]{1,2}\s?[A-Z0-9]{4}'`

---

## 5. Character Auto-Correction Dictionary
When OCR misreads digits or letters on Indian license plates, the following replacements are applied:
- `O`, `Q`, `D` $\rightarrow$ `0`
- `I`, `L` $\rightarrow$ `1`
- `Z` $\rightarrow$ `2`
- `S` $\rightarrow$ `5`
- `B` $\rightarrow$ `8`
- `G` $\rightarrow$ `6`

---

## 6. Origin State Tagging
- `GJ` $\rightarrow$ **Gujarat (Local)** $\rightarrow$ Priority routing to Hub Alpha (Bldg A)
- `MH` $\rightarrow$ **Maharashtra (Out-of-State)** $\rightarrow$ Priority routing to Hub Beta (Bldg B)
- `RJ` $\rightarrow$ **Rajasthan (Out-of-State)** $\rightarrow$ Priority routing to Hub Beta (Bldg B)
