# 🪟 SmartPark AI - Native Windows Desktop Application (`C2B/windows/`)

This directory contains the native C# / .NET Windows desktop client application compiled into an executable (**`SmartParkDesktop.exe`**).

---

## ⚡ Executable & Build Script

- **[`SmartParkDesktop.exe`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/windows/SmartParkDesktop.exe)**: Pre-compiled standalone Windows Desktop GUI executable. Double-click to launch!
- **[`build.bat`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/windows/build.bat)**: Automated batch compiler script compiling C# source files using the built-in Microsoft Visual C# Compiler (`csc.exe`).

---

## 📂 Modular Architecture & Source Code

```
C2B/windows/
├── SmartParkDesktop.exe           # Compiled Windows Executable
├── build.bat                      # 1-Click Rebuild Script
├── SmartParkDesktop.csproj        # MSBuild .NET 8 / Framework Project Config
├── Models/
│   ├── ParkingHub.cs              # Hub data model
│   ├── ParkingSlot.cs             # Slot data model
│   └── Reservation.cs             # VIP pass data model
├── Services/
│   └── ApiService.cs              # HTTP REST Client for /api/status & /api/reserve
├── Views/
│   ├── MainWindow.cs              # Windows Form GUI Layout & FlowPanel Cards
│   └── QrPassDialog.cs            # VIP QR Pass Modal Dialog
└── Program.cs                     # Main Entry Point launching WinForm GUI
```
