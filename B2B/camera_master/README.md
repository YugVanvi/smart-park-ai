# 📹 SmartPark AI - B2B Camera Master Console (`B2B/camera_master/`)

This directory houses the camera configuration and edge ALPR stream monitor console.

---

## 📂 Features & Controls

- **[`index.html`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/camera_master/index.html)**: Master video stream & IP camera setup console served at `http://127.0.0.1:5000/camera-master`.
- **IP Target Switcher**: Hot-swaps ESP32-CAM stream target dynamically via `/api/camera/set_ip`.
- **Motion Trigger HUD**: Super-resolution & binarization diagnostics.
