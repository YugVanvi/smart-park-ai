# 🥽 SmartPark AI - Meta Quest VR Standalone Application (`C2B/vr/meta_quest/`)

This directory contains the standalone VR application written in C# / Unity for Meta Quest 2, Quest 3, and Quest Pro headsets.

---

## 📂 Architecture & Files

- **[`MetaQuestVRManager.cs`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/vr/meta_quest/MetaQuestVRManager.cs)**: Meta OpenXR / OVRPlugin integration script featuring Meta Hand Tracking, Color Passthrough overlay, and 6DoF Touch Controller gesture interactions.
- **[`MetaQuestApiService.cs`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/C2B/vr/meta_quest/MetaQuestApiService.cs)**: UnityWebRequest async client fetching real-time 3D slot availability meshes from `/api/status`.
