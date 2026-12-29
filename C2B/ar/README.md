# 👓 SmartPark AI - Augmented Reality (AR) Windshield HUD (`C2B/ar/`)

This directory contains the Augmented Reality Windshield HUD navigation application written in C# and compiled into a native executable (**`SmartParkAR.exe`**).

---

## ⚡ Executable & Build Script

- **[`SmartParkAR.exe`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/ar/SmartParkAR.exe)**: Pre-compiled standalone AR Windshield HUD executable. Double-click to launch!
- **[`build.bat`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/ar/build.bat)**: Automated 1-click build script compiling C# / Unity source files using `csc.exe`.

---

## 📂 Modular Architecture & Source Code

```
C2B/ar/
├── SmartParkAR.exe                # ⚡ Compiled Native AR Windows Executable
├── build.bat                      # 🛠️ 1-Click Rebuild Script
├── SmartParkAR.csproj             # MSBuild .NET Project Config
├── Models/                        # 📦 AR Spatial Data Models
│   └── ARSlotWaypoint.cs          # AR 3D spatial waypoint model
├── Services/                      # 🌐 API Service Layer
│   └── ARApiService.cs            # HTTP REST Client for AR status & reservations
├── Views/                         # 👓 AR Windshield HUD GUI View
│   └── ARHUDMainWindow.cs         # AR Windshield Compass & 3D Waypoint Projection Window
└── Program.cs                     # 🚀 Main Entry Point launching AR Application
```
