# 🗺️ SmartPark AI System Mindmap & Architecture Map

## 1. System Overview Mindmap (Mermaid)

```mermaid
mindmap
  root((🚗 SmartPark AI System))
    (🌐 Central Web Brain & Gateway - Flask app.py)
      [Decoupled Portals]
        Central Gateway :: /
        Driver Booking Portal :: /consumer
        Operator Command Deck :: /admin
        Camera Master Dashboard :: /camera-master
      [REST API Services]
        /api/status - Live Occupancy
        /api/slots/<building> - 2D Map Grid
        /api/reserve - Pass & QR Gen
        /api/alpr/detect - Plate Gate Entry
        /api/alpr/release - Slot Exit
        /api/camera/set_ip - IP Proxy Switcher
      [Persistence Engine]
        smartpark.db :: SQLite KV Store
        PARKING_SLOTS State
        RESERVATIONS Ledger
        SYSTEM_LOGS Rolling Audit
        TOTAL_REVENUE Tracker
      [Stream Proxy]
        camera_stream_receiver Thread
        /video_feed MJPEG Streamer

    (📹 Edge Hardware & IoT Subsystem)
      [ESP32-CAM Module]
        OV2640 Camera Sensor
        B2B/barrier_hardware/firmware/CameraWebServer
        Port 81 :: /stream MJPEG Feed
        Port 80 :: Config Interface

    (🔍 ALPR Computer Vision Engine - alpr_system.py)
      [Stream Acquisition]
        alpr_engine/stream.py
        MjpegStreamReader Async Loop
      [Automated Motion Detector]
        cv2.accumulateWeighted Background Model
        cv2.absdiff Frame Differencing
        Contour Area Thresholding (>10,000 px)
        8s Motion Cooldown
      [JIT AI Super-Resolution]
        alpr_engine/upscaler.py
        EDSR Neural Network (PyTorch super_image)
        4x Resolution Reconstruction
        NVIDIA CUDA GPU / CPU Fallback
      [Image Preprocessing & OCR]
        alpr_engine/ocr.py
        Grayscale -> 3x3 Gaussian Blur
        Global OTSU Binarization Thresholding
        640x480 Tesseract PSM 4 Sweet-spot
      [Regex & Misread Correction]
        Indian Plate Pattern Matching
        Character Auto-Fix (O->0, Z->2, I->1, etc.)
        Origin State Tagging (GJ, MH, RJ)
      [API Sync Client]
        alpr_engine/api_client.py
        Post-Scan Gate Trigger
        Manual Slot Release Trigger (x key)

    (🏢 Virtual Floor & Gate Routing Manager)
      [Building Hubs]
        Hub Alpha Building A :: Local (GJ)
        Hub Beta Building B :: Out-of-State (MH/RJ)
        City Plaza Building C :: General Access
      [Slot Size Matrix]
        Small S :: Compact / 2-Wheelers
        Medium M :: Sedans / Coupes
        Large L :: SUVs / Trucks
      [Smart Routing Logic]
        Pre-Booked VIP Bay Routing
        State Preference Heuristic
        Vehicle Size Constraint Matching

    (⚡ System Tooling Parent Layer - tooling/)
      [Bootup Automation]
        bootup.bat Multi-process Launcher
      [Data & Utilities Scripts]
        tooling/scripts/extract.py
        tooling/scripts/fix_format.py
      [Hardware Toolchains]
        tooling/tools/arduino-ide.AppImage (Linked to B2B/barrier_hardware/)

    (📱 C2B Multi-Platform Driver Suite - C2B/)
      [In-Car Head Unit]
        C2B/car_android_auto
        Android Auto / Automotive OS
      [Android App]
        C2B/android
        Native Kotlin Android App
      [iOS App]
        C2B/ios
        Native Swift/SwiftUI iOS App
      [Windows Desktop]
        C2B/windows
        Native C# / WinUI 3 App & SmartParkDesktop.exe
      [Linux Desktop]
        C2B/linux
        Native Python/GTK Desktop App & smartpark_linux_app ELF Binary
      [AR HUD]
        C2B/ar
        Unity C# AR Windshield Navigation HUD & SmartParkAR.exe
      [VR Digital Twin]
        C2B/vr
        Unity C# 3D VR Digital Twin Garage & SmartParkVR.exe
      [Meta Quest VR]
        C2B/vr/meta_quest
        Meta Quest 2/3/Pro Hand Tracking App
      [Oculus PC-VR]
        C2B/vr/oculus
        Oculus Rift / Rift S Touch Controller App
      [Web Portal]
        C2B/web_page
        C2B Driver Portal Web App & SmartParkWebDriver.exe Bundle
      [Wear OS Watch]
        C2B/smart_watch/wear_os
        Android Wear OS Jetpack Compose App & Tiles
      [Apple Watch watchOS]
        C2B/smart_watch/watch_os
        Apple Watch watchOS SwiftUI App

    (🏢 B2B Facility Operator & Enterprise Suite - B2B/)
      [ALPR AI Engine Subsystem]
        B2B/alpr_engine
        PyTorch EDSR Super-Resolution & OCR AI Pipeline
      [Core Backend Connector]
        B2B/core_server
        Flask app.py & SQLite smartpark.db Bindings
      [Operator Dashboard]
        B2B/operator_dashboard
        Facility Operator & Gate Override Console
      [Camera Master Monitor]
        B2B/camera_master
        Edge ALPR Stream & IP Switcher Console
      [Fleet Management]
        B2B/fleet_management
        Commercial Fleet VIP Reservation Client
      [Barrier Hardware Driver]
        B2B/barrier_hardware
        Microcontroller & Servo Gate Driver
      [Predictive Analytics]
        B2B/analytics_engine
        Real-time Revenue & Occupancy Telemetry
```

---

## 2. Comprehensive System Component Breakdown

### 🎯 Component 1: Central Web Server & Backend (`app.py`)
- **Framework**: Python Flask with CORS enabled.
- **Portals**:
  - `GET /` -> `index.html`: Central project gateway and landing hub.
  - `GET /consumer` -> `consumer.html`: C2B Driver booking portal with interactive slot selection and QR pass generator.
  - `GET /admin` -> `admin.html`: B2B Operator command deck featuring real-time occupancy meters, cumulative revenue tracking, manual entry/exit triggers, and dynamic 2D floor visualizers for Hubs A, B, and C.
  - `GET /camera-master` -> `camera_master.html`: Live camera feed preview and real-time ESP32 IP configuration module.
- **Database & State Management**:
  - SQLite database `smartpark.db` with key-value table `kv_store`.
  - Atomically saves and restores memory structures for `PARKING_SLOTS`, `RESERVATIONS`, `SYSTEM_LOGS`, and `TOTAL_REVENUE`.
- **Stream Broadcast Proxy**:
  - Dedicated background thread `camera_stream_receiver` grabs frames from the ESP32-CAM over HTTP and broadcasts on `/video_feed` to prevent socket contention.

---

### 🎥 Component 2: IoT Hardware Subsystem (`Andrino CODE/CameraWebServer`)
- **Hardware**: ESP32-CAM microcontroller module with an OV2640 camera sensor.
- **Firmware Stack**: Arduino C++ codebase (`CameraWebServer.ino`, `app_httpd.cpp`, `board_config.h`, `camera_pins.h`).
- **Stream Output**: Transmits continuous MJPEG video stream over local Wi-Fi on HTTP port 81 (`/stream`).

---

### 🧠 Component 3: Edge ALPR Detection Engine (`alpr_system.py` & `alpr_engine/`)
1. **Stream Reader (`alpr_engine/stream.py`)**: Asynchronously reads video frames from `/video_feed`.
2. **Motion Detector (Auto-Gate Trigger)**:
   - Utilizes OpenCV background subtraction with `cv2.accumulateWeighted` and `cv2.absdiff`.
   - Automatically triggers when motion contour area exceeds `10,000` pixels.
   - Enforces an 8-second motion cooldown between consecutive vehicle scans.
3. **JIT AI Super-Resolution (`alpr_engine/upscaler.py`)**:
   - Employs PyTorch and `super_image` EDSR (Enhanced Deep Residual Networks) neural network.
   - Scales pixelated low-resolution plate captures by 400% (4x upscale).
   - Hardware accelerated on NVIDIA CUDA GPUs with CPU fallback.
4. **OCR Preprocessor & Text Extractor (`alpr_engine/ocr.py`)**:
   - Preprocessing pipeline: Grayscale -> 3x3 Gaussian Blur -> OTSU Binarization -> Resize to 640x480 benchmark sweet-spot.
   - OCR Engine: `pytesseract` configured with Page Segmentation Mode 4 (`--psm 4`).
   - Post-Processing: Regex matcher for Indian vehicle plates (`[A-Z]{2}...`) and auto-correction dictionary (e.g., `O/Q/D` -> `0`, `Z` -> `2`, `I/L` -> `1`, `S` -> `5`, `B` -> `8`).
   - Origin Tagging: Identifies `GJ` (Gujarat), `MH` (Maharashtra), `RJ` (Rajasthan), etc.
5. **API Sync Client (`alpr_engine/api_client.py`)**:
   - Syncs detected plate and state tag with `/api/alpr/detect`.
   - Sends slot release requests (`/api/alpr/release`).

---

### 🏢 Component 4: Virtual Floor Manager & Allocation Heuristics
- **Parking Hubs**:
  - **Hub Alpha (Building A)**: Local hub (Gujarat `GJ` vehicles preferred).
  - **Hub Beta (Building B)**: Highway transit hub (Maharashtra `MH` / Rajasthan `RJ` preferred).
  - **Plaza (Building C)**: Premium urban parking plaza (general access).
- **Vehicle Size Compatibility Matrix**:
  - `S` (Small): Fits in `S`, `M`, or `L` slots.
  - `M` (Medium): Fits in `M` or `L` slots.
  - `L` (Large): Fits only in `L` slots.
- **Routing Decision Pipeline**:
  1. **Pre-Booked**: Matches plate against active reservations -> direct to VIP spot.
  2. **Walk-In**: Routes to preferred hub based on state tag (`GJ` -> A, `MH`/`RJ` -> B).
  3. **Fallback**: Allocates any available slot meeting size constraints.

---

### ⚡ Component 5: System Tooling & Launchers
- `bootup.bat`: Windows batch launcher for single-click execution of server, ALPR engine, and browser tabs.
- `scripts/extract.py` & `scripts/fix_format.py`: Utility scripts for data parsing and text format cleanup.
- `tools/arduino-ide.AppImage`: Flashing utility environment for ESP32-CAM firmware.
