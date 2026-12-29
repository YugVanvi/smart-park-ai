# 📜 SmartPark AI - REST API Contracts & Endpoint Specifications

This rule documents the exact REST API contracts implemented in `app.py`. Any changes to these endpoints MUST be reflected across all frontend portals (`consumer.html`, `admin.html`, `camera_master.html`) and python clients (`alpr_engine/api_client.py`).

---

## 1. Occupancy & Status API
- **Endpoint**: `GET /api/status?size={S|M|L}`
- **Response**:
```json
{
  "success": true,
  "buildings": {
    "A": {
      "name": "SmartPark Hub Alpha - Building A",
      "tag": "Local Hub (GJ Preferred)",
      "distance": 0.4,
      "duration": 2,
      "pref_state": "GJ",
      "compatible_available": 12,
      "counts": {
        "S": { "available": 4, "total": 5 },
        "M": { "available": 4, "total": 5 },
        "L": { "available": 5, "total": 5 }
      }
    }
  },
  "selected_vehicle_size": "M"
}
```

---

## 2. Building Slot Grid API
- **Endpoint**: `GET /api/slots/<building_id>`
- **Response**:
```json
{
  "success": true,
  "building_id": "A",
  "name": "SmartPark Hub Alpha - Building A",
  "slots": [
    { "id": "A-S1", "size": "S", "status": "available", "plate": null, "reserved_at": null }
  ]
}
```

---

## 3. C2B VIP Slot Reservation API
- **Endpoint**: `POST /api/reserve`
- **Request Body**:
```json
{
  "building_id": "A",
  "slot_id": "A-M1",
  "vehicle_size": "M",
  "plate": "GJ01AB1234"
}
```
- **Response**:
```json
{
  "success": true,
  "message": "Successfully reserved slot A-M1!",
  "reservation": {
    "id": "RES-A1B2C3",
    "building_id": "A",
    "slot_id": "A-M1",
    "plate": "GJ01AB1234",
    "qr_code_payload": "PARK:A:A-M1:GJ01AB1234:RES-A1B2C3"
  }
}
```

---

## 4. Cancellation API
- **Endpoint**: `POST /api/cancel`
- **Request Body**: `{ "reservation_id": "RES-A1B2C3" }`

---

## 5. ALPR Automatic Gate Entry API
- **Endpoint**: `POST /api/alpr/detect`
- **Request Body**: `{ "plate": "GJ01AB1234", "state_tag": "Gujarat (Local)" }`
- **Response**:
```json
{
  "success": true,
  "building_id": "A",
  "building_name": "SmartPark Hub Alpha - Building A",
  "slot_id": "A-M1",
  "access_type": "Pre-Booked VIP Pass",
  "message": "Access Granted to Pre-Booked Bay A-M1"
}
```

---

## 6. ALPR Slot Release API
- **Endpoint**: `POST /api/alpr/release`
- **Request Body**: `{}` (Frees a random occupied slot for stream testing)

---

## 7. Camera IP Proxy Setting API
- **Endpoint**: `POST /api/camera/set_ip`
- **Request Body**: `{ "ip": "10.113.98.211" }`
