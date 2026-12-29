import urllib.request
import json
import sqlite3
import os

class B2BCoreServerConnector:
    """Connector interfacing B2B enterprise suites directly with Flask app.py and smartpark.db."""

    def __init__(self, base_url="http://127.0.0.1:5000", db_path=None):
        self.base_url = base_url
        if db_path is None:
            root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            db_path = os.path.join(root_dir, "smartpark.db")
        self.db_path = db_path

    def get_live_metrics(self):
        """Fetches live facility metrics from app.py."""
        url = f"{self.base_url}/api/admin/metrics"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            print(f"[B2B SERVER ERROR] {e}")
            return None

    def read_db_kv_store(self, key):
        """Direct read access to SQLite key-value store."""
        if not os.path.exists(self.db_path):
            return None
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM kv_store WHERE key = ?", (key,))
            row = cursor.fetchone()
            conn.close()
            return json.loads(row[0]) if row else None
        except Exception as e:
            print(f"[B2B DB ERROR] {e}")
            return None

if __name__ == "__main__":
    connector = B2BCoreServerConnector()
    print("🔌 B2B Core Server Connector Initialized & Bound to Core app.py!")
