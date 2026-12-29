import json
import urllib.request
from .config import FLASK_API_URL, FLASK_RELEASE_API_URL

MAX_OFFLINE_SLOTS = 5
# Local offline counters (used when Flask server is not reachable)
building_A_slots = MAX_OFFLINE_SLOTS
building_B_slots = MAX_OFFLINE_SLOTS

def sync_detection(state_tag, plate_text):
    """
    Attempt to sync plate detection with Flask backend.
    If the server is unreachable or offline, falls back to local offline slot logic.
    Returns: (web_sync_success, assigned_building, assigned_slot_id, access_class, status_message)
    """
    global building_A_slots, building_B_slots
    web_sync_success = False
    
    try:
        req = urllib.request.Request(
            FLASK_API_URL,
            data=json.dumps({'plate': plate_text}).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        # Attempt contact with web backend with a 2-second timeout
        with urllib.request.urlopen(req, timeout=2.0) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            if res_data.get('success'):
                web_sync_success = True
                b_name = res_data.get('building_name')
                slot_id = res_data.get('slot_id')
                acc_type = res_data.get('type', 'walk_in')
                msg = res_data.get('message', '')
                
                print(f"\n[WEB SYNC] [ACTIVE] Real-time Slot Synced with C2B Portal!")
                print(f"[ACCESS GRANTED]")
                print(f"State: {state_tag} | Plate: {plate_text} | Access Class: {acc_type.upper()}")
                print(f" Assigned Spot: {slot_id} in {b_name}")
                if msg:
                    print(f"[MESSAGE] Live Message: {msg}")
                
                # Sync local counters to reflect general counts
                if "Building A" in b_name and building_A_slots > 0:
                    building_A_slots -= 1
                elif "Building B" in b_name and building_B_slots > 0:
                    building_B_slots -= 1
                    
                return True, b_name, slot_id, acc_type, msg
    except Exception as e:
        # Silently fall back to offline local counters if Flask web server is not running
        pass
        
    if not web_sync_success:
        # --- LOCAL OFFLINE FALLBACK ---
        if building_A_slots == 0 and building_B_slots == 0:
            print("\n[FULL] PARKING FULL! Cannot admit vehicle.")
            return False, None, None, None, "Parking Full"

        # Assign to the building with the most space
        if building_A_slots >= building_B_slots:
            building_A_slots -= 1
            assigned_building = "Building A"
        else:
            building_B_slots -= 1
            assigned_building = "Building B"
            
        print(f"\n[OFFLINE] ACCESS GRANTED (Offline Mode)!")
        print(f"State: {state_tag} | Plate: {plate_text}")
        print(f" Assigned to: {assigned_building}")
        print(f"[STATUS] Bldg A: {building_A_slots} left | Bldg B: {building_B_slots} left")
        
        return False, assigned_building, None, "walk_in", "Offline Assignment"

def release_slot():
    """
    Simulate a vehicle leaving, releasing a slot from local counters.
    """
    global building_A_slots, building_B_slots
    released_b = None
    if building_A_slots < MAX_OFFLINE_SLOTS:
        building_A_slots += 1
        released_b = "Building A"
    elif building_B_slots < MAX_OFFLINE_SLOTS:
        building_B_slots += 1
        released_b = "Building B"
        
    if released_b:
        print(f"\n[EXIT] Car left {released_b}.")
        print(f"[STATUS] Bldg A: {building_A_slots} left | Bldg B: {building_B_slots} left")
    return released_b
