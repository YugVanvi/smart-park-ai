# Contributing to SmartPark AI

Thank you for contributing to **SmartPark AI**! Here's how to get started smoothly.

## Development Workflow

1. **Fork** the repository and create a branch from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. **Set up locally** following the Quick Start steps in [`README.md`](README.md).
3. **Keep core contracts synchronized:**
   - Preserve REST API shapes across `app.py`, `templates/*.html`, and `alpr_engine/api_client.py`.
   - Mirror any state changes (`PARKING_SLOTS`, `RESERVATIONS`, `SYSTEM_LOGS`, `TOTAL_REVENUE`) in both `load_state_from_db()` and `save_state_to_db()`.
   - Update [`.agents/MINDMAP.md`](.agents/MINDMAP.md) when adding routes or components.
4. **Check your changes** before committing:
   ```bash
   python -m py_compile app.py alpr_system.py alpr_engine/*.py
   ```
5. **Never commit secrets or large binaries** (Wi-Fi credentials, `.env`, `.venv/`, `smartpark.db`, `captures/`, or `*.AppImage`).
6. Open a **Pull Request** describing your changes clearly.

## Issue Templates

- [Report a bug](.github/ISSUE_TEMPLATE/bug_report.md)
- [Request a feature](.github/ISSUE_TEMPLATE/feature_request.md)
