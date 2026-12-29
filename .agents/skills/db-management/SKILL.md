---
name: db-management
description: Operational procedures for inspecting, backing up, or resetting the SmartPark SQLite key-value database (smartpark.db).
---

# 💾 Skill: Database Management & State Inspection

This skill details how `smartpark.db` manages atomic key-value state persistence for SmartPark AI.

---

## Database Architecture

- **Database File**: `smartpark.db` (SQLite 3)
- **Table Schema**:
  ```sql
  CREATE TABLE IF NOT EXISTS kv_store (
    key TEXT PRIMARY KEY,
    value TEXT
  );
  ```
- **Managed Keys**:
  1. `PARKING_SLOTS`: Buildings A, B, C slot occupancy map.
  2. `RESERVATIONS`: Driver C2B bookings keyed by `RES-XXXXXX`.
  3. `SYSTEM_LOGS`: Rolling array of system events (max 100).
  4. `TOTAL_REVENUE`: Cumulative revenue integer in INR.

---

## Inspecting Database State

To dump current database values using Python:
```python
import sqlite3, json

conn = sqlite3.connect("smartpark.db")
cur = conn.cursor()
cur.execute("SELECT key, value FROM kv_store")
rows = cur.fetchall()
for key, val in rows:
    print(f"=== {key} ===")
    print(json.dumps(json.loads(val), indent=2))
conn.close()
```

---

## Resetting Database State

To clear state and let `app.py` re-initialize default slots:
1. Stop `app.py`.
2. Delete or rename `smartpark.db`.
3. Restart `app.py` — `init_db()` and `load_state_from_db()` will rebuild fresh default states.
