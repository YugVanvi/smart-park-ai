import datetime
import uuid
import sqlite3
import json
import threading
import time
import urllib.request
import os
from flask import Flask, jsonify, render_template, request, Response
from flask_cors import CORS

app = Flask(__name__, 
            static_folder="static", 
            template_folder="templates")
CORS(app)  # Enable Cross-Origin Resource Sharing for browser security

# --- CONFIGURATION LOADER ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(BASE_DIR, "config")
SETTINGS_FILE = os.path.join(CONFIG_DIR, "settings.json")
DEFAULT_SLOTS_FILE = os.path.join(CONFIG_DIR, "default_parking_slots.json")

def load_json_file(filepath, fallback):
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[CONFIG WARN] Could not read {filepath}: {e}")
    return fallback

APP_SETTINGS = load_json_file(SETTINGS_FILE, {
    "camera": {"default_ip": "10.113.98.211"},
    "economy": {"base_simulated_revenue_inr": 1290, "reservation_fee_inr": 30}
})
DEFAULT_PARKING_SLOTS = load_json_file(DEFAULT_SLOTS_FILE, {})

# --- STREAM BROADCAST PROXY ---
camera_ip = APP_SETTINGS.get("camera", {}).get("default_ip", "10.113.98.211")
latest_frame = None
stream_lock = threading.Lock()
stream_active = False

def camera_stream_receiver():
    global latest_frame, stream_active, camera_ip
    print("[STREAM PROXY] Spawning background thread receiver...")
    while True:
        with stream_lock:
            active_ip = camera_ip
        
        stream_url = f"http://{active_ip}:81/stream"
        print(f"[STREAM PROXY] Attempting connection to ESP32: {stream_url}")
        stream_active = True
        
        try:
            stream = urllib.request.urlopen(stream_url, timeout=5.0)
            bytes_data = b''
            print("[STREAM PROXY] Connected to ESP32 stream successfully!")
            
            while True:
                # Check if IP has been updated
                with stream_lock:
                    if camera_ip != active_ip:
                        print("[STREAM PROXY] Target IP changed. Reconnecting...")
                        break
                
                chunk = stream.read(4096)
                if not chunk:
                    print("[STREAM PROXY] Socket returned empty chunk. Reconnecting...")
                    break
                bytes_data += chunk
                
                a = bytes_data.find(b'\xff\xd8')
                if a != -1:
                    b = bytes_data.find(b'\xff\xd9', a)
                    if b != -1:
                        frame_data = bytes_data[a:b+2]
                        with stream_lock:
                            latest_frame = frame_data
                        bytes_data = bytes_data[b+2:]
                        if len(bytes_data) > 65536:
                            bytes_data = b''
        except Exception as e:
            print(f"[STREAM PROXY] Error: {e}. Retrying in 2 seconds...")
            time.sleep(2.0)

# Start background thread (avoid starting in parent process when debug reloader is active)
if os.environ.get('WERKZEUG_RUN_MAIN') == 'true' or not app.debug:
    threading.Thread(target=camera_stream_receiver, daemon=True).start()

@app.route("/video_feed")
def video_feed():
    """MJPEG stream proxy route."""
    def gen_frames():
        global latest_frame
        last_sent_frame = None
        while True:
            with stream_lock:
                frame_data = latest_frame
            
            if frame_data is not None and frame_data != last_sent_frame:
                last_sent_frame = frame_data
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_data + b'\r\n')
            else:
                time.sleep(0.01) # Poll at 100fps
                
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route("/api/camera/set_ip", methods=["POST"])
def api_camera_set_ip():
    """Sets a new camera IP and restarts the proxy receiver stream connection."""
    global camera_ip
    data = request.json or {}
    new_ip = data.get("ip", "").strip()
    
    if not new_ip:
        return jsonify({"success": False, "error": "IP is required"}), 400
        
    clean_ip = new_ip
    if clean_ip.startswith("http://"): clean_ip = clean_ip[7:]
    if clean_ip.startswith("https://"): clean_ip = clean_ip[8:]
    if clean_ip.endswith("/"): clean_ip = clean_ip[:-1]
    
    if ":" in clean_ip:
        clean_ip = clean_ip.split(":")[0]
    elif "/" in clean_ip:
        clean_ip = clean_ip.split("/")[0]
        
    with stream_lock:
        camera_ip = clean_ip
        
    add_system_log("info", f"Operator camera proxy target updated to: {clean_ip}")
    return jsonify({"success": True, "ip": clean_ip})

# --- DATABASE / STATE MANAGER ---
# Keep state in memory (resets on server restart, perfect for demonstration)
# --- DATABASE / STATE MANAGER ---
PARKING_SLOTS = DEFAULT_PARKING_SLOTS
RESERVATIONS = {}

# --- ADMIN HUD STATE ---
SYSTEM_LOGS = [
    {"timestamp": datetime.datetime.now().strftime("%H:%M:%S"), "type": "info", "message": "SmartPark Operator Command Center Online."},
    {"timestamp": datetime.datetime.now().strftime("%H:%M:%S"), "type": "info", "message": "ALPR Stream stand-by."}
]
TOTAL_REVENUE = APP_SETTINGS.get("economy", {}).get("base_simulated_revenue_inr", 1290)  # Base simulated cumulative revenue in INR

# --- DATABASE PERSISTENCE ---
DB_FILE = "smartpark.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute('CREATE TABLE IF NOT EXISTS kv_store (key TEXT PRIMARY KEY, value TEXT)')
    conn.commit()
    conn.close()

def load_state_from_db():
    global PARKING_SLOTS, RESERVATIONS, SYSTEM_LOGS, TOTAL_REVENUE
    try:
        conn = sqlite3.connect(DB_FILE)
        cur = conn.execute("SELECT key, value FROM kv_store")
        rows = cur.fetchall()
        conn.close()
        
        loaded = {row[0]: json.loads(row[1]) for row in rows}
        if 'PARKING_SLOTS' in loaded:
            PARKING_SLOTS = loaded['PARKING_SLOTS']
        if 'RESERVATIONS' in loaded:
            RESERVATIONS = loaded['RESERVATIONS']
        if 'SYSTEM_LOGS' in loaded:
            SYSTEM_LOGS = loaded['SYSTEM_LOGS']
        if 'TOTAL_REVENUE' in loaded:
            TOTAL_REVENUE = loaded['TOTAL_REVENUE']
    except Exception as e:
        print(f"Warning: Could not load state from DB: {e}")

def save_state_to_db():
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.execute("INSERT OR REPLACE INTO kv_store (key, value) VALUES ('PARKING_SLOTS', ?)", (json.dumps(PARKING_SLOTS),))
        conn.execute("INSERT OR REPLACE INTO kv_store (key, value) VALUES ('RESERVATIONS', ?)", (json.dumps(RESERVATIONS),))
        conn.execute("INSERT OR REPLACE INTO kv_store (key, value) VALUES ('SYSTEM_LOGS', ?)", (json.dumps(SYSTEM_LOGS),))
        conn.execute("INSERT OR REPLACE INTO kv_store (key, value) VALUES ('TOTAL_REVENUE', ?)", (json.dumps(TOTAL_REVENUE),))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Warning: Could not save state to DB: {e}")

# Initialize and load on startup
init_db()
load_state_from_db()

def add_system_log(type_str, message):
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    SYSTEM_LOGS.append({"timestamp": timestamp, "type": type_str, "message": message})
    if len(SYSTEM_LOGS) > 100:  # Cap log size to conserve memory
        SYSTEM_LOGS.pop(0)

# --- HELPER FUNCTIONS ---
def get_matching_slots_count(building_id, size):
    """
    Returns counts of available slots in a building that can accommodate
    a vehicle of a specific size (S, M, L).
    - S vehicle can fit in S, M, L slots.
    - M vehicle can fit in M, L slots.
    - L vehicle can fit only in L slots.
    """
    building = PARKING_SLOTS.get(building_id)
    if not building:
        return 0
    
    count = 0
    for slot in building["slots"]:
        if slot["status"] == "available":
            if size == "S":
                # Small fits anywhere
                count += 1
            elif size == "M" and slot["size"] in ["M", "L"]:
                # Medium fits in M and L
                count += 1
            elif size == "L" and slot["size"] == "L":
                # Large fits only in L
                count += 1
    return count

# --- WEB ENDPOINTS ---
@app.route("/")
def index():
    """Renders the central SmartPark Project Gateway Landing Page."""
    return render_template("index.html")

@app.route("/consumer")
@app.route("/c2b")
def consumer_portal():
    """Renders the clean CtoB Driver/Consumer Parking Portal."""
    return render_template("consumer.html")

# --- API ENDPOINTS ---
@app.route("/api/status", methods=["GET"])
def get_status():
    """Gets real-time occupancy counts for all buildings based on vehicle size."""
    vehicle_size = request.args.get("size", "M")  # default to Medium vehicle if not specified
    
    summary = {}
    for b_id, building in PARKING_SLOTS.items():
        # Count available slots by their EXACT category
        s_avail = sum(1 for s in building["slots"] if s["size"] == "S" and s["status"] == "available")
        m_avail = sum(1 for s in building["slots"] if s["size"] == "M" and s["status"] == "available")
        l_avail = sum(1 for s in building["slots"] if s["size"] == "L" and s["status"] == "available")
        
        # Calculate totals
        s_total = sum(1 for s in building["slots"] if s["size"] == "S")
        m_total = sum(1 for s in building["slots"] if s["size"] == "M")
        l_total = sum(1 for s in building["slots"] if s["size"] == "L")
        
        # Calculate compatible slots available for the driver's current vehicle selection
        compatible_available = get_matching_slots_count(b_id, vehicle_size)
        
        summary[b_id] = {
            "name": building["name"],
            "tag": building["tag"],
            "distance": building["distance"],
            "duration": building["duration"],
            "pref_state": building["pref_state"],
            "compatible_available": compatible_available,
            "counts": {
                "S": {"available": s_avail, "total": s_total},
                "M": {"available": m_avail, "total": m_total},
                "L": {"available": l_avail, "total": l_total}
            }
        }
        
    return jsonify({
        "success": True,
        "buildings": summary,
        "selected_vehicle_size": vehicle_size
    })

@app.route("/api/slots/<building_id>", methods=["GET"])
def get_building_slots(building_id):
    """Returns the full 2D slot array for a specific building."""
    building = PARKING_SLOTS.get(building_id.upper())
    if not building:
        return jsonify({"success": False, "error": "Building not found"}), 404
        
    return jsonify({
        "success": True,
        "building_id": building_id.upper(),
        "name": building["name"],
        "slots": building["slots"]
    })

@app.route("/api/reserve", methods=["POST"])
def reserve_slot():
    """Reserves a specific spot for a driver."""
    data = request.json or {}
    building_id = data.get("building_id", "").upper()
    slot_id = data.get("slot_id", "")
    vehicle_size = data.get("vehicle_size", "M").upper()
    plate = data.get("plate", "").strip().upper()
    
    if not building_id or not slot_id or not plate:
        return jsonify({"success": False, "error": "Missing required fields (building_id, slot_id, plate)"}), 400
        
    building = PARKING_SLOTS.get(building_id)
    if not building:
        return jsonify({"success": False, "error": "Building not found"}), 404
        
    # Find the specific slot
    target_slot = None
    for slot in building["slots"]:
        if slot["id"] == slot_id:
            target_slot = slot
            break
            
    if not target_slot:
        return jsonify({"success": False, "error": f"Slot {slot_id} not found in Building {building_id}"}), 404
        
    if target_slot["status"] != "available":
        return jsonify({"success": False, "error": f"Slot {slot_id} is already occupied or reserved"}), 400
        
    # Validate vehicle size compatibility
    # S vehicle: Fits S, M, L
    # M vehicle: Fits M, L
    # L vehicle: Fits only L
    slot_size = target_slot["size"]
    compatible = False
    if vehicle_size == "S":
        compatible = True
    elif vehicle_size == "M" and slot_size in ["M", "L"]:
        compatible = True
    elif vehicle_size == "L" and slot_size == "L":
        compatible = True
        
    if not compatible:
        return jsonify({"success": False, "error": f"Vehicle of size {vehicle_size} cannot fit in a {slot_size} slot!"}), 400
        
    # Process Reservation
    reservation_id = f"RES-{uuid.uuid4().hex[:6].upper()}"
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    target_slot["status"] = "reserved"
    target_slot["plate"] = plate
    target_slot["reserved_at"] = timestamp
    
    reservation = {
        "id": reservation_id,
        "building_id": building_id,
        "building_name": building["name"],
        "slot_id": slot_id,
        "slot_size": slot_size,
        "vehicle_size": vehicle_size,
        "plate": plate,
        "timestamp": timestamp,
        "qr_code_payload": f"PARK:{building_id}:{slot_id}:{plate}:{reservation_id}"
    }
    
    global TOTAL_REVENUE
    RESERVATIONS[reservation_id] = reservation
    fee = APP_SETTINGS.get("economy", {}).get("reservation_fee_inr", 30)
    TOTAL_REVENUE += fee  # Add fee to live owner dashboard
    
    add_system_log("success", f"C2B Web Booking: Pass {reservation_id} for Slot {slot_id} [Plate: {plate}]")
    
    save_state_to_db()
    
    return jsonify({
        "success": True,
        "message": f"Successfully reserved slot {slot_id}!",
        "reservation": reservation
    })

@app.route("/api/cancel", methods=["POST"])
def cancel_reservation():
    """Cancels an active reservation and frees the slot."""
    data = request.json or {}
    reservation_id = data.get("reservation_id", "").upper()
    
    reservation = RESERVATIONS.get(reservation_id)
    if not reservation:
        return jsonify({"success": False, "error": "Reservation record not found"}), 404
        
    building_id = reservation["building_id"]
    slot_id = reservation["slot_id"]
    
    building = PARKING_SLOTS.get(building_id)
    if building:
        for slot in building["slots"]:
            if slot["id"] == slot_id and slot["status"] == "reserved":
                slot["status"] = "available"
                slot["plate"] = None
                slot["reserved_at"] = None
                break
                
    global TOTAL_REVENUE
    # Remove reservation record
    RESERVATIONS.pop(reservation_id, None)
    TOTAL_REVENUE = max(0, TOTAL_REVENUE - 30)  # Refund
    
    add_system_log("error", f"C2B Web Cancel: Voided Pass {reservation_id} for Slot {slot_id}")
    
    save_state_to_db()
    
    return jsonify({
        "success": True,
        "message": f"Reservation {reservation_id} has been cancelled. Slot {slot_id} is now available."
    })

@app.route("/api/release-slot", methods=["POST"])
def release_slot():
    """Releases an occupied slot directly (Simulates vehicle exit)."""
    data = request.json or {}
    building_id = data.get("building_id", "").upper()
    slot_id = data.get("slot_id", "")
    
    building = PARKING_SLOTS.get(building_id)
    if not building:
        return jsonify({"success": False, "error": "Building not found"}), 404
        
    released = False
    for slot in building["slots"]:
        if slot["id"] == slot_id and slot["status"] in ["occupied", "reserved"]:
            old_plate = slot["plate"]
            slot["status"] = "available"
            slot["plate"] = None
            slot["reserved_at"] = None
            released = True
            break
            
    if released:
        add_system_log("info", f"Operator Exit Command: Slot {slot_id} vacated. Gate barrier raised.")
        save_state_to_db()
        return jsonify({"success": True, "message": f"Slot {slot_id} released successfully!"})
    else:
        return jsonify({"success": False, "error": f"Slot {slot_id} is not occupied or reserved"}), 400

# --- INTEGRATED ALPR CAMERA PIPELINE API ---
@app.route("/api/alpr/detect", methods=["POST"])
def alpr_detect():
    """
    Endpoint for our edge ALPR camera to trigger parking gate assignments.
    When ESP32-CAM captures a plate and processes it, it calls this endpoint.
    """
    data = request.json or {}
    plate = data.get("plate", "").strip().upper()
    
    if not plate:
        return jsonify({"success": False, "error": "No plate content received"}), 400
        
    print(f"\n[ALPR WEB BRIDGE] Gate Camera read license plate: '{plate}'")
    
    # 1. Search for an active reservation matching this license plate
    matching_reservation = None
    for res_id, res in RESERVATIONS.items():
        if res["plate"] == plate:
            matching_reservation = res
            break
            
    if matching_reservation:
        # ACCESS GRANTED (Pre-booked)
        b_id = matching_reservation["building_id"]
        slot_id = matching_reservation["slot_id"]
        
        # Transition slot from reserved to occupied
        building = PARKING_SLOTS[b_id]
        for slot in building["slots"]:
            if slot["id"] == slot_id:
                slot["status"] = "occupied"
                break
                
        # Remove from reservations pool
        RESERVATIONS.pop(matching_reservation["id"], None)
        
        add_system_log("success", f"ALPR GATE IN: Plate {plate} verified! Auto-opened gate. Parked in VIP reserved bay {slot_id}")
        
        save_state_to_db()
        print(f"👉 Pre-booked VIP Car! Plate: {plate} | Assigned: {slot_id} in {building['name']}")
        return jsonify({
            "success": True,
            "access": "granted",
            "type": "vip_reserved",
            "building_id": b_id,
            "building_name": building["name"],
            "slot_id": slot_id,
            "message": f"Welcome back! Please park in reserved slot {slot_id}."
        })
        
    # 2. No reservation exists: Ad-hoc assignment (Walk-in Car)
    # Classify State: Local GJ -> Bldg A | Out of state MH/RJ -> Bldg B | Others -> Bldg C or least occupied
    if "GJ" in plate:
        b_id = "A"
    elif "MH" in plate or "RJ" in plate:
        b_id = "B"
    else:
        # Default to Building C or whichever has the most total space
        b_id = "C"
        
    # Vehicle size classification fallback for cameras (Usually reads standard sedans/medium size)
    # We will search for an available Medium slot, if none then Large, if none then Small.
    building = PARKING_SLOTS[b_id]
    assigned_slot = None
    
    # Search order for walk-ins: M -> L -> S
    search_order = ["M", "L", "S"]
    for size_pref in search_order:
        for slot in building["slots"]:
            if slot["size"] == size_pref and slot["status"] == "available":
                assigned_slot = slot
                break
        if assigned_slot:
            break
            
    # If preferred building is completely full, scan other buildings
    if not assigned_slot:
        other_buildings = [k for k in PARKING_SLOTS.keys() if k != b_id]
        for alt_b_id in other_buildings:
            alt_building = PARKING_SLOTS[alt_b_id]
            for size_pref in search_order:
                for slot in alt_building["slots"]:
                    if slot["size"] == size_pref and slot["status"] == "available":
                        assigned_slot = slot
                        b_id = alt_b_id
                        building = alt_building
                        break
                if assigned_slot:
                    break
            if assigned_slot:
                break
                
    if assigned_slot:
        # Allocate slot on the spot
        assigned_slot["status"] = "occupied"
        assigned_slot["plate"] = plate
        
        add_system_log("success", f"ALPR GATE IN: Plate {plate} (Walk-in). Rerouted. Parked in bay {assigned_slot['id']} in {building['name']}")
        
        save_state_to_db()
        print(f"👉 Ad-hoc Allocation! Plate: {plate} | Assigned: {assigned_slot['id']} in {building['name']}")
        return jsonify({
            "success": True,
            "access": "granted",
            "type": "walk_in",
            "building_id": b_id,
            "building_name": building["name"],
            "slot_id": assigned_slot["id"],
            "message": f"Access granted! Please park in slot {assigned_slot['id']}."
        })
    else:
        add_system_log("error", f"ALPR GATE DENIED: Plate {plate} rejected. Entire facility is full!")
        print(f"❌ Parking Full for Plate: {plate}!")
        return jsonify({
            "success": False,
            "access": "denied",
            "reason": "PARKING FULL",
            "message": "Sorry, all parking spaces in our facilities are currently full!"
        }), 200  # Return 200 with success: False so standard clients handle it cleanly

# --- BTOB OPERATOR DASHBOARD ROUTING ---
@app.route("/admin")
def admin_portal():
    """Renders the Business Operator Admin Panel Dashboard."""
    return render_template("admin.html")

@app.route("/camera-master")
def camera_master():
    """Renders the standalone isolated Camera Hardware Controls popup."""
    return render_template("camera_master.html")

@app.route("/api/camera/control", methods=["GET"])
def camera_control():
    """Proxy manual camera controls to the ESP32."""
    global camera_ip
    var = request.args.get('var')
    val = request.args.get('val')
    with stream_lock:
        esp_ip = camera_ip
    url = f"http://{esp_ip}/control?var={var}&val={val}"
    try:
        import urllib.request
        urllib.request.urlopen(url, timeout=3)
        add_system_log("info", f"Operator Camera Control: Updated {var} to {val}")
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/admin/metrics", methods=["GET"])
def get_admin_metrics():
    """Compiles high-level operator stats, rolling syslogs, and active list."""
    total_slots_count = 0
    occupied_count = 0
    reserved_count = 0
    available_count = 0
    
    building_stats = {}
    for b_id, building in PARKING_SLOTS.items():
        slots = building["slots"]
        total = len(slots)
        occ = sum(1 for s in slots if s["status"] == "occupied")
        res = sum(1 for s in slots if s["status"] == "reserved")
        avail = sum(1 for s in slots if s["status"] == "available")
        
        total_slots_count += total
        occupied_count += occ
        reserved_count += res
        available_count += avail
        
        building_stats[b_id] = {
            "name": building["name"],
            "total": total,
            "occupied": occ,
            "reserved": res,
            "available": avail
        }
        
    active_vehicles = []
    for b_id, building in PARKING_SLOTS.items():
        for slot in building["slots"]:
            if slot["status"] != "available":
                active_vehicles.append({
                    "building_id": b_id,
                    "building_name": building["name"],
                    "slot_id": slot["id"],
                    "slot_size": slot["size"],
                    "status": slot["status"],
                    "plate": slot["plate"],
                    "time": slot["reserved_at"] or "Instant Check-in"
                })
                
    return jsonify({
        "success": True,
        "metrics": {
            "total_slots": total_slots_count,
            "occupied": occupied_count,
            "reserved": reserved_count,
            "available": available_count,
            "revenue": TOTAL_REVENUE,
            "building_stats": building_stats
        },
        "active_vehicles": active_vehicles,
        "system_logs": SYSTEM_LOGS
    })

@app.route("/api/admin/reset", methods=["POST"])
def admin_reset_system():
    """Clears all occupied and reserved spots, refunding revenue to base."""
    global TOTAL_REVENUE
    for b_id, building in PARKING_SLOTS.items():
        for slot in building["slots"]:
            slot["status"] = "available"
            slot["plate"] = None
            slot["reserved_at"] = None
            
    RESERVATIONS.clear()
    TOTAL_REVENUE = 120  # reset to base
    
    add_system_log("info", "OPERATOR OVERRIDE: Global facility reset executed. All bays vacated.")
    save_state_to_db()
    return jsonify({"success": True, "message": "Facility cleared successfully!"})

@app.route("/api/admin/gate-override", methods=["POST"])
def admin_gate_override():
    """Logs manual operator overrides from the Admin console."""
    data = request.json or {}
    gate_type = data.get("gate", "entrance").upper()
    action = data.get("action", "open").upper()
    
    add_system_log("info", f"OPERATOR OVERRIDE: Manual {action} command sent to {gate_type} gate barrier.")
    return jsonify({"success": True, "message": f"Gate {action} sequence initiated."})

if __name__ == "__main__":
    print("\n" + "="*50)
    print("🚀 SMART PARKING WEB PORTAL SERVER STARTING...")
    print("👉 Driver Website URL: http://localhost:5000")
    print("👉 Edge ALPR API Endpoint: http://localhost:5000/api/alpr/detect")
    print("="*50 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=True)
