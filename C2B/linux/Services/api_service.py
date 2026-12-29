import json
import urllib.request
from Models.parking_hub import ParkingHub, Reservation

BASE_URL = "http://127.0.0.1:5000/api"

def fetch_hubs(vehicle_size="M"):
    hubs = []
    try:
        url = f"{BASE_URL}/status?size={vehicle_size}"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=3.0) as response:
            data = json.loads(response.read().decode("utf-8"))
            if data.get("success"):
                buildings = data.get("buildings", {})
                for b_id, b in buildings.items():
                    hubs.append(ParkingHub(
                        hub_id=b_id,
                        name=b.get("name"),
                        tag=b.get("tag"),
                        distance=b.get("distance"),
                        duration=b.get("duration"),
                        compatible_available=b.get("compatible_available")
                    ))
    except Exception as e:
        print(f"[LINUX API ERROR] {e}")
    return hubs

def reserve_slot(building_id, slot_id, vehicle_size, plate):
    try:
        url = f"{BASE_URL}/reserve"
        payload = {
            "building_id": building_id,
            "slot_id": slot_id,
            "vehicle_size": vehicle_size,
            "plate": plate
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=3.0) as response:
            data = json.loads(response.read().decode("utf-8"))
            if data.get("success"):
                res = data.get("reservation", {})
                return Reservation(
                    res_id=res.get("id"),
                    building_id=res.get("building_id"),
                    building_name=res.get("building_name"),
                    slot_id=res.get("slot_id"),
                    vehicle_size=res.get("vehicle_size"),
                    plate=res.get("plate"),
                    qr_code_payload=res.get("qr_code_payload")
                )
    except Exception as e:
        print(f"[LINUX RESERVE ERROR] {e}")
    return None
