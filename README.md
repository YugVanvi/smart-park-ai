<div align="center">

# 🚗 SmartPark AI

**IoT-Driven Smart Parking Management with Real-Time Edge ALPR & AI Super-Resolution**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-REST%20API-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-EDSR%204x%20SR-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org/)
[![Tesseract](https://img.shields.io/badge/OCR-Tesseract%20PSM%204-4285F4)](https://github.com/tesseract-ocr/tesseract)
[![SQLite](https://img.shields.io/badge/Database-SQLite%203-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)

*A decoupled, dual-sided platform connecting everyday drivers (C2B) and facility operators (B2B) through automated ESP32-CAM license plate recognition, deep-learning upscaling, and live slot routing.*

[Features](#-key-features) • [Architecture](#-system-architecture) • [Quick Start](#-quick-start) • [API Reference](#-rest-api-reference) • [Project Structure](#-project-structure)

</div>

---

## ✨ Key Features

- **Autonomous Edge ALPR (`alpr_system.py`)**
  - Connects to an **ESP32-CAM** MJPEG stream (via Flask proxy `/video_feed`).
  - Uses OpenCV background subtraction (`cv2.accumulateWeighted`) with a configurable contour threshold (`10,000 px`) and `8 s` cooldown to automatically detect arriving vehicles.
  - Supports manual gate testing controls right from the OpenCV window: `c` (scan plate), `x` (release slot), `q` (quit).
- **Just-In-Time (JIT) 4× AI Super-Resolution (`alpr_engine/upscaler.py`)**
  - Runs the PyTorch **EDSR** neural network (`eugenesiow/edsr-base`, 4× scale) on trigger only, with automatic **CUDA → CPU** fallback and bicubic fallback if model loading fails.
- **Smart OCR & Plate Auto-Correction (`alpr_engine/ocr.py`)**
  - Preprocesses frames with grayscale conversion, 3×3 Gaussian blur, OTSU binarization, and 640×480 resizing.
  - Runs Tesseract (`--psm 4`) with Indian plate regex parsing and common OCR misread auto-correction (`O/Q/D → 0`, `Z → 2`, `I/L → 1`, `S → 5`, `B → 8`).
- **Virtual Floor Manager & Dynamic Routing (`app.py`)**
  - **Pre-booked vehicles** are matched and routed straight to their reserved VIP slot.
  - **Walk-ins** are routed by state prefix: `GJ` → Building A (Local Hub), `MH`/`RJ` → Building B (Highway Transit Hub), general/other → Building C (City Plaza), enforcing vehicle size constraints (`S`, `M`, `L`).
- **Zero-Data-Loss Persistence (`smartpark.db`)**
  - SQLite 3 key-value store persisting `PARKING_SLOTS`, `RESERVATIONS`, `SYSTEM_LOGS` (rolling 100 entries), and `TOTAL_REVENUE` automatically via `load_state_from_db()` and `save_state_to_db()`.
- **Multi-Portal Web UI + C2B/B2B Client Ecosystem**
  - Unified Flask backend serving **Gateway** (`/`), **Driver Booking Portal** (`/consumer`), **Operator Command Deck** (`/admin`), and **Camera Master Console** (`/camera-master`), alongside modular B2B operator tooling and 9 C2B client target blueprints (Android, iOS, Windows, Linux, AR, VR, Android Auto, Web, Smartwatch).

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    CAM["ESP32-CAM Gate Stream<br/>(MJPEG :81/stream)"] --> PROXY["Flask Stream Proxy<br/>/video_feed"]
    PROXY --> ALPR["ALPR Engine (alpr_system.py)<br/>Motion → 4x EDSR SR → Tesseract OCR"]
    ALPR -->|"POST /api/alpr/detect"| SERVER["Flask Core Server (app.py)<br/>Virtual Floor Manager + REST API"]
    SERVER <--> DB[("SQLite Store<br/>smartpark.db")]
    SERVER --> C2B["Driver Portal<br/>/consumer & C2B Clients"]
    SERVER --> B2B["Operator Deck<br/>/admin & /camera-master"]
```

### Parking Hubs (Default Template — [`config/default_parking_slots.json`](config/default_parking_slots.json))

| Hub | Name | Preference | Slots | Sizes |
| :--- | :--- | :--- | :---: | :--- |
| **Building A** | SmartPark Hub Alpha | Local (`GJ`) | 15 | 5× S, 5× M, 5× L |
| **Building B** | SmartPark Hub Beta | Highway (`MH` / `RJ`) | 15 | 5× S, 5× M, 5× L |
| **Building C** | SmartPark Plaza | General Access | 10 | 3× S, 4× M, 3× L |

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+** (CUDA GPU optional — falls back to CPU automatically)
- **Tesseract OCR**
  - Windows default path: `C:\Program Files\Tesseract-OCR\tesseract.exe`
  - Linux: install via your package manager (`sudo apt install tesseract-ocr`)
- *(Optional)* **ESP32-CAM** streaming MJPEG on your local Wi-Fi network

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/YugVanvi/smart-park-ai.git
cd smart-park-ai
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **Linux / macOS:** `source .venv/bin/activate`

Install packages:

```bash
pip install -r requirements.txt
pip install flask pillow super-image
```

### 2. Configure Settings (Optional)

Edit [`config/settings.json`](config/settings.json) to match your local environment:

```json
{
  "server": { "host": "127.0.0.1", "port": 5000 },
  "camera": { "default_ip": "10.113.98.211", "stream_port": 81 },
  "alpr": {
    "tesseract_cmd_windows": "C:\\Program Files\\Tesseract-OCR\\tesseract.exe",
    "motion_cooldown_seconds": 8,
    "motion_threshold_area": 10000,
    "ocr_psm": 4
  },
  "upscaler": { "model_name": "eugenesiow/edsr-base", "scale_factor": 4 },
  "economy": { "base_simulated_revenue_inr": 1290, "reservation_fee_inr": 30 }
}
```

### 3. Run the System

- **One-click on Windows:** double-click [`bootup.bat`](bootup.bat) to start the Flask server, ALPR engine, and all web portals.
- **Manual (two terminals):**

```bash
# Terminal 1 — Core Flask Web Server
python app.py

# Terminal 2 — Autonomous ALPR Engine
python -u alpr_system.py
```

### 4. Open the Portals

| Portal | URL | Purpose |
| :--- | :--- | :--- |
| Central Gateway | `http://127.0.0.1:5000/` | Unified hub & navigation |
| Driver Booking Portal | `http://127.0.0.1:5000/consumer` | Live slot lookup, booking & QR passes |
| Operator Command Deck | `http://127.0.0.1:5000/admin` | Occupancy, revenue, logs & overrides |
| Camera Master Console | `http://127.0.0.1:5000/camera-master` | Live ESP32-CAM IP & stream control |

---

## 📡 REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/status` | Full parking status across all hubs |
| `GET` | `/api/slots/<building_id>` | Slot list for a specific building (`A`, `B`, `C`) |
| `POST` | `/api/reserve` | Reserve a parking slot (returns reservation ID) |
| `POST` | `/api/cancel` | Cancel an active reservation |
| `POST` | `/api/release-slot` | Release an occupied slot when a vehicle exits |
| `POST` | `/api/alpr/detect` | Submit a detected license plate for routing & assignment |
| `GET` | `/video_feed` | Proxied MJPEG video stream from the gate camera |
| `POST` | `/api/camera/set_ip` | Update the active ESP32-CAM IP address |
| `GET` | `/api/camera/control` | Retrieve camera control telemetry |
| `GET` | `/api/admin/metrics` | Operator occupancy, revenue, and log metrics |
| `POST` | `/api/admin/gate-override` | Manual barrier/gate override |
| `POST` | `/api/admin/reset` | Reset parking state to default configuration |

---

## 📂 Project Structure

```text
smart-park-ai/
├── app.py                        # Core Flask server, REST API & SQLite persistence
├── alpr_system.py                # Autonomous motion trigger & ALPR runner
├── bootup.bat                    # One-click Windows launcher
├── requirements.txt              # Python dependencies
├── alpr_engine/                  # Modular computer-vision & OCR engine
│   ├── api_client.py             # Backend sync & offline fallback logic
│   ├── config.py                 # Runtime configuration loader
│   ├── ocr.py                    # Thresholding, Tesseract OCR & plate correction
│   ├── stream.py                 # Threaded MJPEG stream reader
│   └── upscaler.py               # PyTorch EDSR 4x super-resolution (CUDA/CPU)
├── config/
│   ├── settings.json             # Server, camera, ALPR & economy config
│   └── default_parking_slots.json# Initial building & slot layout templates
├── templates/                    # Flask HTML portals (index, consumer, admin, camera_master)
├── static/                       # CSS & JS assets
├── B2B/                          # Enterprise operator, fleet, barrier & analytics suite
├── C2B/                          # Multi-platform driver clients (mobile, desktop, AR/VR, wearables)
├── docs/                         # System documentation & IoT research references
├── tooling/                      # Utility scripts & hardware toolchain docs
└── .agents/                      # Architecture mindmap, agent rules & operational skills
```

> **Note on Hardware Toolchains:** The standalone Linux `arduino-ide.AppImage` (~193 MB) is excluded from Git to stay under GitHub's 100 MB file limit. Download Arduino IDE directly from [arduino.cc](https://www.arduino.cc/en/software) to flash ESP32-CAM / barrier servo firmware (see [`tooling/tools/README.md`](tooling/tools/README.md)).

---

## 📚 Additional Documentation

- [Official System Documentation](docs/SMART_PARK_DOCUMENTATION.md)
- [System Mindmap](.agents/MINDMAP.md)
- [B2B Enterprise Suite](B2B/README.md)
- [C2B Multi-Platform Clients](C2B/README.md)
- [Ground Truth & Architecture Rules](.agents/AGENTS.md)

---

## 🛠️ Tech Stack

**Backend:** Python, Flask, SQLite 3 · **AI / Vision:** PyTorch, `super-image` (EDSR), OpenCV, Tesseract OCR, NumPy, Pillow · **Frontend:** HTML5, CSS3 (Glassmorphism), Vanilla JavaScript · **Edge Hardware:** ESP32-CAM, Servo Gate Barriers
