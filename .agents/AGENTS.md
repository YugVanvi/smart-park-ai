# 🛡️ SmartPark AI - Ground Truth & Agent Instructions

This document is the **Single Source of Truth (SSOT)** for the SmartPark AI repository. All AI coding agents operating on this codebase MUST read and strictly adhere to these architectural contracts, database schemas, and maintenance rules.

---

## 🎯 MANDATORY RULE: Keep Data & Documentation Relevant on Changes

Whenever you modify any code, backend endpoints, database structure, ALPR logic, or UI templates:
1. **Synchronize System Documentation**: Update [`.agents/MINDMAP.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/MINDMAP.md) and [`docs/SMART_PARK_DOCUMENTATION.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/docs/SMART_PARK_DOCUMENTATION.md) to reflect any new routes, schema fields, background threads, or parameters.
2. **Preserve API Contracts**: Never alter existing Flask API request/response structures (`/api/status`, `/api/reserve`, `/api/alpr/detect`, `/api/alpr/release`, `/api/camera/set_ip`) without updating all frontend callers (`consumer.html`, `admin.html`, `camera_master.html`) and python clients (`alpr_engine/api_client.py`).
3. **Atomic DB Persistence**: Any changes to state variables (`PARKING_SLOTS`, `RESERVATIONS`, `SYSTEM_LOGS`, `TOTAL_REVENUE`) MUST be mirrored in `load_state_from_db()` and `save_state_to_db()` in [`app.py`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/app.py).

---

## 🏛️ System Core Architecture (Ground Truth)

### 1. Dual-Process Architecture
- **Flask Web Server (`app.py`)**: Runs on `http://127.0.0.1:5000/`. Handles web UI rendering, REST APIs, stream proxying, and database persistence.
- **ALPR Detection Engine (`alpr_system.py`)**: Runs independently. Captures frames from `/video_feed`, monitors motion, runs GPU AI Super-Resolution, invokes Tesseract OCR, and posts detections to `app.py`.
- **Startup Script (`bootup.bat`)**: Launches both processes asynchronously alongside web browser tabs.

### 2. Database Schema (`smartpark.db`)
- SQLite 3 table: `kv_store(key TEXT PRIMARY KEY, value TEXT)`
- Keys:
  - `'PARKING_SLOTS'`: Dict containing Building A (Hub Alpha - Local GJ), Building B (Hub Beta - Highway MH/RJ), and Building C (City Plaza). Each building has an array of slots with properties: `id`, `size` (`S`/`M`/`L`), `status` (`available`/`occupied`/`reserved`), `plate`, `reserved_at`.
  - `'RESERVATIONS'`: Dict of active reservations keyed by `RES-xxxxxx`.
  - `'SYSTEM_LOGS'`: Array of max 100 rolling log entries (`timestamp`, `type`, `message`).
  - `'TOTAL_REVENUE'`: Numeric cumulative revenue in INR.

### 3. ALPR & Computer Vision Pipeline
- **Stream Receiver**: MJPEG stream from ESP32-CAM (or proxy `/video_feed`).
- **Motion Trigger**: Background accumulator (`cv2.accumulateWeighted`) with 10,000px contour area threshold and 8s cooldown.
- **JIT Super-Resolution**: PyTorch EDSR model upscaling frame by 4x (`upscaled_capture.png`).
- **OCR Preprocessing**: Grayscale -> 3x3 Gaussian Blur -> OTSU Binarization -> Resize to 640x480 sweet spot (`thresh_capture.png`).
- **OCR Parsing**: Tesseract `--psm 4` with Indian plate regex `[A-Z]{2}...` and misread auto-correction (`O/Q/D` -> `0`, `Z` -> `2`, `I/L` -> `1`, `S` -> `5`, `B` -> `8`).
- **Routing Rules**:
  1. Active Reservation Match -> Reserved VIP Slot.
  2. Walk-in -> `GJ` to Bldg A, `MH`/`RJ` to Bldg B, General to Bldg C.
  3. Size Fit -> `S` fits S/M/L, `M` fits M/L, `L` fits L only.

### 4. Configuration Management Layer (`config/`)
- `config/settings.json`: Central config store for server ports, camera IPs, socket timeouts, motion detection thresholds, OCR parameters, and PyTorch EDSR model names.
- `config/default_parking_slots.json`: Dynamic building slot templates (Building A, B, C) loaded if `smartpark.db` has no initial state.

---

## 🔄 Change Synchronization Protocol

Before marking any task as complete, an agent MUST perform the following checks:
1. Did I change any endpoints or state keys? -> Update `.agents/MINDMAP.md` Mermaid diagram & component specs.
2. Did I add/remove dependencies? -> Update `requirements.txt`.
3. Did I alter background threads or stream settings? -> Test `app.py` stream proxy and `alpr_engine/config.py`.
4. Verification: Run syntax/import validation on modified files.
