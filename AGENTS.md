# 🛡️ SmartPark AI - Single Source of Truth (SSOT)

Refer to the main Ground Truth Base in [`.agents/AGENTS.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/AGENTS.md) and System Mindmap in [`.agents/MINDMAP.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/MINDMAP.md).

## Mandatory Synchronization Rule
Whenever making architectural, API, or state model changes, AI agents MUST:
1. Keep [`.agents/MINDMAP.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/MINDMAP.md) updated with any new routes or components.
2. Mirror state changes in `load_state_from_db()` and `save_state_to_db()` in [`app.py`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/app.py).
3. Maintain existing REST API contracts across frontend portals (`consumer.html`, `admin.html`, `camera_master.html`) and python clients (`alpr_engine/api_client.py`).
