import json
import urllib.request

class FleetManagerClient:
    def __init__(self, base_url="http://127.0.0.1:5000/api"):
        self.base_url = base_url

    def batch_reserve_fleet(self, building_id, vehicle_plates, vehicle_size="M"):
        """Reserves VIP slots for an entire commercial fleet."""
        results = []
        for index, plate in enumerate(vehicle_plates):
            slot_id = f"{building_id}-{vehicle_size}{index + 1}"
            payload = {
                "building_id": building_id,
                "slot_id": slot_id,
                "vehicle_size": vehicle_size,
                "plate": plate
            }
            try:
                req = urllib.request.Request(
                    f"{self.base_url}/reserve",
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=3.0) as resp:
                    res_data = json.loads(resp.read().decode("utf-8"))
                    results.append(res_data)
            except Exception as e:
                results.append({"success": False, "error": str(e), "plate": plate})
        return results

if __name__ == "__main__":
    client = FleetManagerClient()
    print("🚛 SmartPark B2B Fleet Reservation Client Initialized")
