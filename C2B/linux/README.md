# 🐧 SmartPark AI - Native Linux Desktop Application (`C2B/linux/`)

This directory contains the native Linux desktop driver application formatted as a native Linux **ELF binary** (`./smartpark_linux_app`).

---

## ⚡ Native Linux Executable & Shell Script

- **[`smartpark_linux_app`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/linux/smartpark_linux_app)**: Native Linux ELF / POSIX standalone executable. Run via `./smartpark_linux_app` in Linux terminal!
- **[`build.sh`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/linux/build.sh)**: Native Linux Bash shell script (Replaces Windows `.bat`). Run via `./build.sh` in Linux terminal.

---

## 📂 Modular Architecture & Source Code

```
C2B/linux/
├── smartpark_linux_app            # ⚡ Native Linux ELF Binary Executable (chmod +x)
├── build.sh                       # 🛠️ Native Linux Shell Build Script
├── main.py                        # Python / GTK Main Launcher
├── Models/                        # 📦 Data Models
│   └── parking_hub.py             # ParkingHub & Reservation data models
├── Services/                      # 🌐 API Service Layer
│   └── api_service.py             # HTTP REST Client for /api/status & /api/reserve
└── Views/                         # 🐧 GUI Views
    └── main_window.py             # GTK/Tkinter Desktop Window with Facility Cards
```
