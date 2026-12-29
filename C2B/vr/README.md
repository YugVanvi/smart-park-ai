# 🥽 SmartPark AI - Virtual Reality (VR) Suite (`C2B/vr/`)

This directory contains VR 3D Digital Twin Garage applications for standalone Windows VR executables (**`SmartParkVR.exe`**), Meta Quest headsets, and Oculus PC-VR runtimes.

---

## ⚡ Executable & Build Script

- **[`SmartParkVR.exe`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/vr/SmartParkVR.exe)**: Pre-compiled standalone VR 3D Digital Twin Garage executable. Double-click to launch!
- **[`build.bat`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/vr/build.bat)**: Automated batch compiler script for compiling C# source files using the Microsoft Visual C# Compiler (`csc.exe`).

---

## 📂 Headset Targets & Modular Architecture

```
C2B/vr/
├── SmartParkVR.exe                # ⚡ Compiled Native VR Windows Executable
├── build.bat                      # 🛠️ 1-Click Rebuild Script
├── SmartParkVR.csproj             # MSBuild .NET Project Config
├── meta_quest/                    # 🥽 Meta Quest 2 / Quest 3 / Quest Pro App
│   ├── MetaQuestVRManager.cs      # Meta Hand Tracking & Passthrough OVRPlugin Script
│   ├── MetaQuestApiService.cs     # Quest UnityWebRequest REST Service
│   └── README.md
├── oculus/                        # 🥽 Oculus Rift / Rift S PC-VR App
│   ├── OculusRiftVRManager.cs     # Oculus Touch Controller 6DoF Script
│   ├── OculusApiService.cs        # PC-VR Network Service
│   └── README.md
├── Models/                        # 📦 Standalone VR Data Models
│   └── VRGarageSlot.cs            # 3D spatial slot model
├── Services/                      # 🌐 API Service Layer
│   └── VRApiService.cs            # HTTP REST Client for 3D slot meshes & reservations
├── Views/                         # 🥽 3D VR Simulator GUI View
│   └── VRMainWindow.cs            # 3D Mesh Renderer Window for Buildings A, B, C
└── Program.cs                     # 🚀 Main Entry Point launching VR Application
```
