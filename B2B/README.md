# 🏢 SmartPark AI - B2B Facility Operator & Enterprise Suite (`B2B/`)

This directory houses the **Business-to-Business (B2B)** facility management, security operator, fleet logistics, camera telemetry, hardware gate control, and core server/ALPR AI engine integration modules.

---

## 📂 B2B Suite Inventory

1. **[`alpr_engine/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/alpr_engine)**: B2B Enterprise ALPR Service (`alpr_b2b_service.py`) connecting core AI upscaler (`alpr_engine/upscaler.py`), OCR (`alpr_engine/ocr.py`), and motion detection (`alpr_engine/motion.py`).
2. **[`core_server/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/core_server)**: B2B Core Backend Server Connector (`server_connector.py`) interfacing directly with Flask `app.py` REST APIs and `smartpark.db` SQLite store.
3. **[`operator_dashboard/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/operator_dashboard)**: Facility Manager Operator Dashboard (`admin.html`) for manual barrier overrides, revenue tracking, and global resets.
4. **[`camera_master/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/camera_master)**: Edge ALPR IP Camera Stream Console (`camera_master.html`) for real-time camera IP configuration and JIT PyTorch diagnostics.
5. **[`fleet_management/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/fleet_management)**: Commercial Fleet & Logistics Client (`fleet_client.py`) for automated bulk VIP reservations.
6. **[`barrier_hardware/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/barrier_hardware)**: Microcontroller & Servo Gate Barrier Driver (`hardware_driver.py`) signaling physical barrier actuation.
7. **[`analytics_engine/`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/B2B/analytics_engine)**: Predictive Analytics & Revenue Exporter (`analytics.py`) for real-time facility telemetry reporting.
