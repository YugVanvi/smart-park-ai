# 🚗 SmartPark AI - In-Car Android Auto / Automotive OS App (`C2B/car_android_auto/`)

This directory contains the in-car Automotive application written in **Kotlin** using the **Android Jetpack Car App Library (`androidx.car.app`)**.

---

## 📂 Modular Architecture & Source Code

```
C2B/car_android_auto/
├── AndroidManifest.xml            # 📄 CarAppService & Automotive OS Declaration
├── CarSession.kt                  # 🚗 Car App Lifecycle Session Controller
├── Models/                        # 📦 Kotlin Data Models
│   └── CarParkingHub.kt           # CarParkingHub & CarReservation data models
├── Services/                      # 🌐 Automotive API & Service Layer
│   ├── CarApiClient.kt            # HTTP REST Client for /api/status & /api/reserve
│   └── CarParkingService.kt       # CarAppService host binder
└── Screens/                       # 🖥️ Android Head Unit Screens
    ├── CarHomeScreen.kt           # ItemListTemplate for head unit navigation display
    └── CarReservationScreen.kt    # 1-Tap steering wheel booking screen
```
