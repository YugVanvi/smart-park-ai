# 🤖 SmartPark AI - Native Android Application (`C2B/android/`)

This directory contains the native Android driver application written in **Kotlin & Jetpack Compose**.

---

## 📂 Modular Architecture & Source Code

```
C2B/android/
├── AndroidManifest.xml            # 📄 Android Manifest & Permission Declarations
├── Models/                        # 📦 Kotlin Data Models
│   └── AndroidParkingHub.kt       # AndroidParkingHub & AndroidReservation data models
├── Services/                      # 🌐 Android Network Layer
│   └── ApiService.kt              # HTTP REST Client for /api/status & /api/reserve
└── Ui/                            # 🎨 Jetpack Compose UI Layer
    ├── MainActivity.kt            # Main Compose Activity with Class Filter Chips & Facility Cards
    └── QrPassActivity.kt          # VIP Pass Modal Activity
```
