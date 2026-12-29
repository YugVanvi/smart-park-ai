---
name: alpr-testing
description: Step-by-step procedures for testing the ALPR engine, running motion triggers, and performing manual scan/release actions.
---

# 🚀 Skill: ALPR System Testing & Simulation Runbook

This skill provides step-by-step workflows for testing the edge ALPR detection engine, running manual plate scans, simulating motion triggers, and releasing parking bays.

---

## Workflow 1: Booting system components

1. **Launch Full Stack via Batch Launcher**:
   ```cmd
   bootup.bat
   ```
   This will start `app.py` on `http://127.0.0.1:5000/`, start `alpr_system.py`, and launch browser tabs for `/`, `/consumer`, `/admin`, and `/camera-master`.

2. **Launch Server Individually**:
   ```cmd
   .venv\Scripts\python.exe app.py
   ```

3. **Launch ALPR Engine Individually**:
   ```cmd
   .venv\Scripts\python.exe -u alpr_system.py
   ```

---

## Workflow 2: Keyboard Controls in ALPR Window

When `alpr_system.py` is running, focus the OpenCV camera window (`Main Gate ALPR`) and use these key controls:

| Key | Action | Description |
|---|---|---|
| `c` | **Manual Scan** | Triggers EDSR 4x super-resolution and Tesseract OCR scan instantly. |
| `x` | **Slot Release** | Sends POST request to `/api/alpr/release` to free an occupied slot. |
| `q` | **Quit Engine** | Gracefully closes video windows and exits `alpr_system.py`. |

---

## Workflow 3: Debug Image Verification

After triggering a scan, inspect the generated debug captures:
- `upscaled_capture.png`: Clean 4x EDSR PyTorch upscaled image.
- `thresh_capture.png`: 640x480 binarized OTSU thresholded image passed directly into Tesseract OCR.
