import urllib.request
import json

def generate_occupancy_report():
    """Generates B2B facility occupancy & revenue report."""
    url = "http://127.0.0.1:5000/api/admin/metrics"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=3.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data.get("success"):
                metrics = data.get("metrics", {})
                print("\n==========================================")
                print("📊 SMARTPARK B2B PREDICTIVE ANALYTICS REPORT")
                print("==========================================")
                print(f"💰 Total Cumulative Revenue: ₹{metrics.get('revenue', 0)}")
                print(f"🚗 Occupied Bays: {metrics.get('occupied', 0)} / {metrics.get('total_slots', 0)}")
                print(f"🎫 VIP Reserved Bays: {metrics.get('reserved', 0)}")
                print(f"✅ Available Bays: {metrics.get('available', 0)}")
                print("==========================================\n")
                return metrics
    except Exception as e:
        print(f"[ANALYTICS ERROR] {e}")
    return None

if __name__ == "__main__":
    generate_occupancy_report()
