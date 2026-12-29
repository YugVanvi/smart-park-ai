# 📱 SmartPark AI - C2B Multi-Platform Client Suite

This directory contains client-side implementations across 9 distinct platform targets for everyday drivers (C2B consumers).

---

## 🏛️ Architecture & Zero-Duplication Policy

All C2B driver clients (Mobile, Desktop, Immersive AR/VR, In-Car, Web, Wearable) share a **single, unified REST API backend** hosted by `app.py`. There is **zero code duplication** across platforms:

- **Unified REST Endpoints**: All 9 clients consume the same Flask API (`/api/status`, `/api/reserve`, `/api/slots/<building>`).
- **Web Portal Integration**:
  - `templates/consumer.html`: The active Flask server-side template served at `http://127.0.0.1:5000/consumer` (and `/c2b`).
  - `C2B/web_page/`: The modular client web assets (`index.html`, `styles.css`, `app.js`) matching native spatial, desktop & mobile app structures.

---

## 📂 Platform Suite Inventory

1. **[`android/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/android)**: Native Android app in Kotlin (`MainActivity.kt`, `ApiService.kt`, `QrPassActivity.kt`).
2. **[`ios/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/ios)**: Native iOS app in Swift & SwiftUI (`SmartParkApp.swift`, `ContentView.swift`, `ApiService.swift`, `QrPassView.swift`).
3. **[`windows/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/windows)**: Native Windows Desktop App in C# / WinUI 3 (`SmartParkDesktop.exe`, `Program.cs`, `ApiService.cs`).
4. **[`linux/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/linux)**: Native Linux Desktop App in Python / GTK (`smartpark_linux_app` ELF binary, `main_window.py`).
5. **[`ar/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/ar)**: Augmented Reality Windshield HUD (`SmartParkAR.exe`, `ARHUDMainWindow.cs`, `ARApiService.cs`).
6. **[`vr/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/vr)**: Virtual Reality 3D Digital Twin Garage (`SmartParkVR.exe`, `meta_quest`, `oculus`, `VRMainWindow.cs`).
7. **[`car_android_auto/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/car_android_auto)**: Android Auto / Automotive Head Unit interface (`CarHomeScreen.kt`, `CarParkingService.kt`).
8. **[`web_page/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/web_page)**: Standalone Web Driver Portal component & executable bundle (`SmartParkWebDriver.exe`, `src/index.html`).
9. **[`smart_watch/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/smart_watch)**: Wearable apps for WearOS (`wear_os/`) and Apple Watch watchOS (`watch_os/`).
