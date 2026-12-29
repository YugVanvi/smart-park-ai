# 🍎 SmartPark AI - Native iOS Application (`C2B/ios/`)

This directory contains the native iOS / iPadOS driver application written in **Swift 5 & SwiftUI**.

---

## 📂 Modular Architecture & Source Code

```
C2B/ios/
├── SmartParkApp.swift             # 🚀 SwiftUI @main Application Entry Point
├── SmartPark.xcodeproj/          # 📱 Xcode Project Configuration
├── Models/                        # 📦 Swift Data Models
│   └── ParkingHub.swift           # ParkingHub & Reservation Codable models
├── Services/                      # 🌐 Swift Async Network Layer
│   └── ApiService.swift           # URLSession HTTP REST Client for /api/status & /api/reserve
├── ViewModels/                    # ⚙️ SwiftUI ViewModel Layer
│   └── DriverPortalViewModel.swift# ObservableObject managing vehicle class & pass states
└── Views/                         # 🎨 SwiftUI Views
    ├── ContentView.swift          # Main Driver Dashboard with Segmented Class Pickers
    └── QrPassView.swift           # VIP Pass Sheet Modal
```
