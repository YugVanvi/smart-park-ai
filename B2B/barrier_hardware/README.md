# 🚧 SmartPark AI - B2B Barrier Hardware & Microcontroller Suite (`B2B/barrier_hardware/`)

This directory houses hardware barrier drivers, ESP32-CAM firmware (`CameraWebServer`), and physical microcontroller integration tools for Servo barrier gates.

---

## 📂 Features & Firmware

- **[`firmware/CameraWebServer/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/barrier_hardware/firmware/CameraWebServer)**: ESP32-CAM Arduino C++ firmware sketch for gate camera stream broadcasting.
- **[`hardware_driver.py`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/barrier_hardware/hardware_driver.py)**: Python hardware controller sending barrier actuation signals (`OPEN`/`CLOSE`) to physical gates via HTTP/Serial API.
- **[`tools/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/barrier_hardware/tools)**: Microcontroller flashing toolchains (`arduino-ide.AppImage`).
