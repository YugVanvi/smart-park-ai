# Ground Truth & Change Synchronization Rule

## Always Keep System Data & Documentation Synchronized

1. **Mindmap Maintenance**: Whenever endpoints, database structures, or core modules are changed, update [`.agents/MINDMAP.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/MINDMAP.md).
2. **Ground Truth Contract**: Check [`.agents/AGENTS.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/AGENTS.md) before making structural edits to ensure database keys (`PARKING_SLOTS`, `RESERVATIONS`, `SYSTEM_LOGS`, `TOTAL_REVENUE`) and API contracts remain intact.
3. **Database Sync**: Ensure `load_state_from_db()` and `save_state_to_db()` in `app.py` stay updated for any new memory state variables.
4. **Verification**: Always verify Python syntax and run verification commands after code edits.
