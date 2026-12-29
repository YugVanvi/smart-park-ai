# 🚗 SmartPark AI: Official System Documentation

*Updated: May 22, 2026*

This document provides a comprehensive, up-to-date summary of the SmartPark AI system, detailing its architecture, technical stack, operations, and the recent integration of automated motion detection and database persistence.

---

## 1. Project Overview & Architecture
**SmartPark AI** is a state-of-the-art, IoT-driven smart parking management system. We designed a decoupled, dual-sided architecture that bridges the gap between everyday drivers (C2B) and facility garage operators (B2B) in real-time, utilizing edge AI to automatically read license plates.

**The Decoupled 3-Portal Web Architecture:**
*   **Central Gateway (`/`):** A unified landing page acting as the project hub.
*   **Driver Booking Portal (`/consumer`):** A clean, customer-facing application allowing drivers to book spaces, view real-time layouts, and generate QR passes.
*   **Operator Command Deck (`/admin`):** A secure dashboard for facility operators providing live occupancy metrics, revenue tracking, and a rolling system log terminal.

**The Hardware & AI Pipeline:**
*   **Edge Hardware (ESP32-CAM):** Placed at the gate, streaming a live MJPEG video feed over local Wi-Fi.
*   **ALPR Engine (`alpr_system.py`):** An edge computing node that intercepts the stream, auto-detects moving vehicles, super-resolves the image using AI, and reads the license plate using Tesseract OCR.
*   **Central Brain (`app.py`):** The Flask server that receives the plate data, verifies reservations, executes the "Virtual Floor Manager" logic to route vehicles, and permanently stores the data.

---

## 2. Technical Stack
*   **Backend:** Python 3 with Flask (`app.py`), utilizing an SQLite JSON Key-Value store (`smartpark.db`) for robust data persistence.
*   **Frontend UI:** Vanilla HTML5, CSS3 (Glassmorphism design), and JavaScript.
*   **Computer Vision:** OpenCV (`cv2`) for high-speed frame processing, background subtraction motion detection, blurring, and OTSU thresholding.
*   **AI Super-Resolution:** PyTorch combined with the `super_image` library (EDSR Neural Network) to reconstruct and upscale pixelated plates by 400% on the GPU.
*   **OCR Engine:** Tesseract OCR (PSM 4) managed via `pytesseract`. (Cross-platform compatible for both Windows and Linux environments).

---

## 3. Core Systems & Operations

### A. The Automated ALPR Pipeline (`alpr_system.py`)
The system runs completely autonomously without manual intervention.
1.  **Background Subtraction Motion Detection:** The system continuously compares the live feed against a slowly-updating background model (`cv2.accumulateWeighted`). When a vehicle pulls into the frame and stops, it triggers an 8-second motion cooldown and initiates the ALPR scan automatically.
2.  **JIT (Just-In-Time) AI Upscaling:** To prevent thermal throttling, the EDSR model lies in standby. Upon motion trigger, the GPU processes the clean frame, scaling it up 4x (`upscaled_capture.png`).
3.  **Sweet-Spot Preprocessing:** The upscaled frame is converted to grayscale, smoothed with a 3x3 Gaussian blur, and processed with global OTSU thresholding to isolate the plate text perfectly in black and white (`thresh_capture.png`). It is then resized to 640x480 (Tesseract's sweet spot).
4.  **Intelligent Auto-Correction:** The raw text is passed through a custom regex pattern matcher that identifies standard Indian plate formats and auto-corrects common OCR misreads (e.g., changing 'Q' to '0', 'Z' to '2').

### B. Virtual Floor Assignment Logic
The virtual manager divides parking allocation dynamically:
*   **Pre-Booked:** Vehicles with reservations are instantly routed to their VIP bay.
*   **Walk-ins:**
    *   **Gujarat Plates (`GJ`):** Routed to Building A (Local Parking).
    *   **Maharashtra/Rajasthan Plates (`MH`/`RJ`):** Routed to Building B (Out-of-State).
    *   **Fallback:** Assigned to any available slot based on vehicle size constraints.

### C. Persistent Database Engine
System state is no longer volatile. The system utilizes a lightweight `sqlite3` integration in `app.py`:
*   `load_state_from_db()` pulls the entire virtual floor layout, active reservations, system logs, and total revenue into memory on boot.
*   `save_state_to_db()` commits the state in the background instantly whenever a vehicle enters, exits, or a reservation is made, ensuring zero data loss during server restarts.

---

## 4. Environment & Deployment Notes
*   **Cross-Platform Tesseract:** The code intelligently detects your OS. On Windows (`nt`), it utilizes `C:\Program Files\Tesseract-OCR\tesseract.exe`. On Linux, it uses the standard PATH variable.
*   **ESP32 Stream Target:** The camera IP is currently set to `http://10.113.98.211:81/stream`. Ensure your ESP32 is locked to this IP on your local network.
*   **GPU Processing:** Built primarily for Nvidia Blackwell (`sm_120`), but includes a graceful fallback loop to CPU upscaling if the GPU or CUDA environment is unavailable.

*(Note: Legacy plans referencing JDBC/Java migration or manual key-press ALPR triggers have been officially deprecated and removed from the active blueprint as we successfully implemented modern SQLite persistence and Automated OpenCV triggers in Python).*
