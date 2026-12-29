# 🌐 SmartPark AI - Driver Web App, Desktop Executable & Mobile Containers (`C2B/web_page/`)

This directory houses the driver web application codebase along with Desktop Executable bundles (**`SmartParkWebDriver.exe`**) and Mobile App Containers (Android WebView & iOS WKWebView).

---

## 📱 How the Web Application Runs on Mobile

When running on mobile devices (smartphones & tablets), the web application operates seamlessly via 3 modalities:

1. **Responsive Web Browser / PWA (Progressive Web App)**:
   - Configured with `src/manifest.json`.
   - Drivers open Safari / Chrome and tap **"Add to Home Screen"** for a full-screen, 1-tap app experience without needing an app store download.
2. **Native Android WebView Container ([`mobile_host/android/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/web_page/mobile_host/android))**:
   - Embeds the web app into a native Android APK window via `android.webkit.WebView` with hardware acceleration.
3. **Native iOS WKWebView Container ([`mobile_host/ios/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/web_page/mobile_host/ios))**:
   - Embeds the web app into a native iOS App Bundle via `WebKit.WKWebView` with native iOS touch gestures.

---

## 📂 Complete Modular Architecture

```
C2B/web_page/
├── SmartParkWebDriver.exe         # ⚡ Compiled Native Windows Executable
├── build.bat                      # 🛠️ 1-Click Rebuild Script
├── package.json                   # Node.js / Electron App Configuration
├── main.js                        # Electron Desktop Main Process Entry Point
├── src/                           # 🌐 Web Frontend Source Code
│   ├── index.html                 # Full Driver Portal Application Page (22.4 KB)
│   ├── styles.css                 # Cyber-Glassmorphism Stylesheet (34.9 KB)
│   ├── app.js                     # Web Application Engine & Canvas Renderer (25.2 KB)
│   └── manifest.json              # PWA Mobile App Manifest
├── desktop_host/                  # 🖥️ Native C# Host Launcher Source
│   ├── Program.cs                 # WinForm App Launcher
│   └── WebBrowserWindow.cs        # Native Desktop Host Window
└── mobile_host/                   # 📱 Mobile Web Container Hosts
    ├── android/
    │   └── AndroidWebViewActivity.kt # Native Android WebView Activity
    └── ios/
        └── iOSWebViewViewController.swift # Native iOS WKWebView View Controller
```
