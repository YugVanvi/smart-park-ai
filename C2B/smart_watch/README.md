# ⌚ SmartPark AI - Smartwatch Wearable Suite (`C2B/smart_watch/`)

This directory contains smartwatch client applications for Android Wear OS and Apple Watch watchOS.

---

## 📂 Modular Architecture & Subfolders

```
C2B/smart_watch/
├── wear_os/                       # ⌚ Android Wear OS Smartwatch App (Kotlin)
│   ├── WearOsMainActivity.kt      # Wear Compose Main Activity
│   ├── WearApiService.kt          # Wear OS REST Client for /api/status
│   ├── WearTileService.kt        # Wear OS Tile Complications Provider
│   └── README.md
└── watch_os/                      # ⌚ Apple Watch watchOS App (Swift & SwiftUI)
    ├── WatchOSApp.swift           # watchOS App Main Scene
    ├── WatchContentView.swift     # SwiftUI Watch View with Pass Sheet
    ├── WatchApiService.swift      # URLSession Network Layer
    └── README.md
```
