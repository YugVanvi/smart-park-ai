<div align="center">

<img src="assets/banner.svg" alt="SmartPark AI — IoT + Edge AI Parking Suite" width="100%" />

<br />

[![CI Checks](https://github.com/YugVanvi/smart-park-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/YugVanvi/smart-park-ai/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-REST%20API-0F172A?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-EDSR%204x%20SR-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-Vision-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![GitHub stars](https://img.shields.io/github/stars/YugVanvi/smart-park-ai?style=flat-square&color=22d3ee)](https://github.com/YugVanvi/smart-park-ai/stargazers)
[![Last commit](https://img.shields.io/github/last-commit/YugVanvi/smart-park-ai?style=flat-square&color=10b981)](https://github.com/YugVanvi/smart-park-ai/commits/main)

<p>
  <a href="#-highlights"><b>Highlights</b></a> •
  <a href="#-alpr-pipeline"><b>ALPR Pipeline</b></a> •
  <a href="#-system-architecture"><b>Architecture</b></a> •
  <a href="#-quick-start"><b>Quick Start</b></a> •
  <a href="#-rest-api-reference"><b>API</b></a> •
  <a href="#-b2b--c2b-ecosystem"><b>Ecosystem</b></a>
</p>

</div>

---

<p align="center">
  <img src="assets/smartpark-showcase.jpg" alt="SmartPark AI automated edge camera scanning a vehicle at a smart parking barrier gate" width="100%" />
  <br />
  <sub><em>Concept visual: Edge ESP32-CAM gate scanning an arriving vehicle for autonomous slot routing and real-time bay illumination.</em></sub>
</p>

## 🌟 Highlights

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🎥 Autonomous Edge ALPR</h3>
      Streams live MJPEG video from an <b>ESP32-CAM</b> via the Flask proxy (<code>/video_feed</code>). OpenCV background subtraction (<code>cv2.accumulateWeighted</code>) automatically detects arriving vehicles with a <code>10,000 px</code> threshold and <code>8 s</code> cooldown—plus instant keyboard overrides (<code>c</code> scan, <code>x</code> exit, <code>q</code> quit).
    </td>
    <td width="50%" valign="top">
      <h3>🧠 JIT 4× AI Super-Resolution</h3>
      To keep thermals low, the PyTorch <b>EDSR</b> neural network (<code>eugenesiow/edsr-base</code>) runs on-demand when motion triggers. Automatically falls back from <b>CUDA GPU → CPU → bicubic resize</b> so it runs anywhere reliably.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🔤 Smart OCR &amp; Auto-Correction</h3>
      Applies grayscale conversion, <code>3×3</code> Gaussian blur, OTSU binarization, and <code>640×480</code> resizing before running <b>Tesseract (<code>--psm 4</code>)</b>. Indian plate regex matching heals common misreads (<code>O/Q/D → 0</code>, <code>Z → 2</code>, <code>I/L → 1</code>, <code>S → 5</code>, <code>B → 8</code>).
    </td>
    <td width="50%" valign="top">
      <h3>🗄️ Zero-Data-Loss Routing &amp; Storage</h3>
      Routes pre-booked drivers straight to VIP slots and walk-ins by state code (<code>GJ → Bldg A</code>, <code>MH/RJ → Bldg B</code>, general → <code>Bldg C</code>) with size checks (<code>S/M/L</code>). All state persists atomically in SQLite 3 (<code>smartpark.db</code>).
    </td>
  </tr>
</table>

---

## ⚡ ALPR Pipeline

<p align="center">
  <img src="assets/pipeline.svg" alt="SmartPark AI 4-Stage ALPR Pipeline: Motion Trigger, 4x EDSR Upscale, OCR & Correction, Smart Routing" width="100%" />
</p>

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    CAM["📷 ESP32-CAM<br/>MJPEG :81/stream"] --> PROXY["🌐 Flask Proxy<br/>/video_feed"]
    PROXY --> ALPR["⚙️ ALPR Engine<br/>alpr_system.py"]
    ALPR -->|"POST /api/alpr/detect"| SERVER["🧠 Flask Core Server<br/>app.py"]
    SERVER <--> DB[("🗄️ SQLite 3<br/>smartpark.db")]
    SERVER --> C2B["🚗 Driver Portal<br/>/consumer & C2B Apps"]
    SERVER --> B2B["🏢 Operator Deck<br/>/admin & /camera-master"]
```

### 🏢 Parking Hubs & Routing Rules

| Hub | Facility | Preferred Plates | Total Slots | Size Distribution |
| :--- | :--- | :---: | :---: | :--- |
| **Building A** | SmartPark Hub Alpha | `GJ` (Local) | **15** | `5× S` · `5× M` · `5× L` |
| **Building B** | SmartPark Hub Beta | `MH` / `RJ` (Highway) | **15** | `5× S` · `5× M` · `5× L` |
| **Building C** | SmartPark Plaza | General Access | **10** | `3× S` · `4× M` · `3× L` |

*(Defined in [`config/default_parking_slots.json`](config/default_parking_slots.json))*

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+** *(CUDA GPU optional — auto-fallback to CPU)*
- **Tesseract OCR** — Windows default: `C:\Program Files\Tesseract-OCR\tesseract.exe` · Linux: `sudo apt install tesseract-ocr`
- *(Optional)* **ESP32-CAM** streaming MJPEG over local Wi-Fi

### 1. Clone & Set Up Environment

```bash
git clone https://github.com/YugVanvi/smart-park-ai.git
cd smart-park-ai
python -m venv .venv
```

Activate your virtual environment:
- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **Linux / macOS:** `source .venv/bin/activate`

Install dependencies:

```bash
pip install -r requirements.txt
pip install flask pillow super-image
```

### 2. Launch SmartPark AI

| Mode | Command |
| :--- | :--- |
| **One-click (Windows)** | Double-click [`bootup.bat`](bootup.bat) to start the server, ALPR engine, and all web portals |
| **Manual — Terminal 1** | `python app.py` |
| **Manual — Terminal 2** | `python -u alpr_system.py` |

### 3. Open the Web Portals

| Portal | URL | Role |
| :--- | :--- | :--- |
| **Central Gateway** | `http://127.0.0.1:5000/` | Unified landing hub |
| **Driver Booking Portal** | `http://127.0.0.1:5000/consumer` | Live bay availability, booking & QR passes |
| **Operator Command Deck** | `http://127.0.0.1:5000/admin` | Occupancy, revenue, logs & overrides |
| **Camera Master Console** | `http://127.0.0.1:5000/camera-master` | ESP32-CAM IP & live stream diagnostics |

---

## 📡 REST API Reference

<details>
<summary><b>Click to expand all 12 Flask endpoints</b></summary>

<br />

| Method | Endpoint | Description |
| :---: | :--- | :--- |
| `GET` | `/api/status` | Full parking status across Buildings A, B, and C |
| `GET` | `/api/slots/<building_id>` | Slot list for a specific hub (`A`, `B`, or `C`) |
| `POST` | `/api/reserve` | Reserve a parking slot (returns `RES-xxxxxx`) |
| `POST` | `/api/cancel` | Cancel an active reservation |
| `POST` | `/api/release-slot` | Release an occupied slot on vehicle exit |
| `POST` | `/api/alpr/detect` | Submit a detected plate for routing & assignment |
| `GET` | `/video_feed` | Proxied MJPEG stream from the gate ESP32-CAM |
| `POST` | `/api/camera/set_ip` | Update the active ESP32-CAM IP address |
| `GET` | `/api/camera/control` | Retrieve camera control telemetry |
| `GET` | `/api/admin/metrics` | Operator occupancy, revenue, and rolling log metrics |
| `POST` | `/api/admin/gate-override` | Trigger a manual gate/barrier override |
| `POST` | `/api/admin/reset` | Reset state back to `default_parking_slots.json` |

</details>

---

## ⚙️ Configuration

<details>
<summary><b>Click to expand <code>config/settings.json</code> reference</b></summary>

<br />

```json
{
  "server": { "host": "127.0.0.1", "port": 5000 },
  "camera": { "default_ip": "10.113.98.211", "stream_port": 81, "socket_timeout_seconds": 10.0 },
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

</details>

---

## 🌐 B2B & C2B Ecosystem

All client targets consume the **single unified REST API** hosted by [`app.py`](app.py).

| Side | Modules / Platform Targets |
| :--- | :--- |
| **🏢 B2B Suite ([`B2B/`](B2B/README.md))** | ALPR Enterprise Service · Core Server Connector · Operator Dashboard · Camera Master · Fleet Management · Barrier Hardware & ESP32 Firmware · Analytics Engine |
| **🚗 C2B Clients ([`C2B/`](C2B/README.md))** | Android (Kotlin) · iOS (SwiftUI) · Windows (C# / WinUI 3) · Linux (Python / GTK) · AR Windshield HUD · VR Digital Twin (Meta Quest & Oculus) · Android Auto · Web Portal · WearOS & watchOS |

---

## 📂 Project Structure

<details>
<summary><b>Click to expand full directory tree</b></summary>

<br />

```text
smart-park-ai/
├── app.py                          # Core Flask server, REST API & SQLite persistence
├── alpr_system.py                  # Autonomous motion trigger & ALPR runner
├── bootup.bat                      # One-click Windows launcher
├── requirements.txt                # Python dependencies
├── assets/                         # README banner, pipeline SVG & showcase visual
├── alpr_engine/                    # Modular CV & OCR engine
│   ├── api_client.py               # Backend sync & offline fallback logic
│   ├── config.py                   # Runtime config loader
│   ├── ocr.py                      # Thresholding, Tesseract OCR & plate correction
│   ├── stream.py                   # Threaded MJPEG stream reader
│   └── upscaler.py                 # PyTorch EDSR 4x super-resolution (CUDA/CPU)
├── config/
│   ├── settings.json               # Server, camera, ALPR & economy config
│   └── default_parking_slots.json  # Initial building & slot layout templates
├── templates/                      # HTML portals (index, consumer, admin, camera_master)
├── static/                         # CSS & JS assets
├── B2B/                            # Facility operator, fleet, barrier & analytics suite
├── C2B/                            # Multi-platform driver client blueprints (9 targets)
├── docs/                           # System documentation & IoT research references
├── tooling/                        # Utility scripts & hardware toolchain docs
└── .agents/                        # Architecture mindmap, rules & operational skills
```

</details>

> **Hardware Toolchain Note:** The standalone Linux `arduino-ide.AppImage` (~193 MB) is excluded from Git to stay under GitHub's 100 MB file limit. Download Arduino IDE directly from [arduino.cc](https://www.arduino.cc/en/software) to flash ESP32-CAM and servo barrier firmware (see [`tooling/tools/README.md`](tooling/tools/README.md)).

---

## 📚 Documentation & Community

- 📖 [Official System Documentation](docs/SMART_PARK_DOCUMENTATION.md)
- 🗺️ [System Mindmap](.agents/MINDMAP.md)
- 🤝 [Contributing Guide](CONTRIBUTING.md)
- 🐛 [Report a Bug](.github/ISSUE_TEMPLATE/bug_report.md) · 💡 [Request a Feature](.github/ISSUE_TEMPLATE/feature_request.md)

<div align="center">
  <br />
  <sub>Built with <b>Python · Flask · PyTorch · OpenCV · Tesseract · SQLite · ESP32-CAM</b></sub>
  <br />
  <sub>If you found SmartPark AI useful, consider giving it a ⭐ on GitHub!</sub>
</div>
