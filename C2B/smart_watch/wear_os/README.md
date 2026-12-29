# ⌚ SmartPark AI - Android Wear OS Smartwatch Application (`C2B/smart_watch/wear_os/`)

This directory contains the Android Wear OS smartwatch application written in Kotlin using Jetpack Wear Compose & Wear Tiles.

---

## 📂 Architecture & Files

- **[`WearOsMainActivity.kt`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/smart_watch/wear_os/WearOsMainActivity.kt)**: Wear OS main Compose UI activity displaying glanceable parking pass & spot counts.
- **[`WearApiService.kt`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/smart_watch/wear_os/WearApiService.kt)**: Async network service interfacing with Flask backend `/api/status`.
- **[`WearTileService.kt`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/smart_watch/wear_os/WearTileService.kt)**: Wear OS Tile Provider for 1-tap smartwatch home screen complications.
