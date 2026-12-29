import time
import urllib.request
import json

class BarrierHardwareDriver:
    """Interface driver for physical ESP32-CAM & Servo Gate Barriers."""
    def __init__(self, server_url="http://127.0.0.1:5000"):
        self.server_url = server_url

    def trigger_gate(self, gate_type="entrance", action="open"):
        url = f"{self.server_url}/api/admin/gate-override"
        payload = {"gate": gate_type, "action": action}
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                print(f"[BARRIER DRIVER] Command sent: {action.upper()} to {gate_type.upper()}")
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            print(f"[BARRIER ERROR] Failed to signal gate barrier: {e}")
            return None

if __name__ == "__main__":
    driver = BarrierHardwareDriver()
    driver.trigger_gate("entrance", "open")
