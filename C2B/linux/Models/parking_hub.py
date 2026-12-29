class ParkingHub:
    def __init__(self, hub_id, name, tag, distance, duration, compatible_available):
        self.id = hub_id
        self.name = name
        self.tag = tag
        self.distance = distance
        self.duration = duration
        self.compatible_available = compatible_available

class Reservation:
    def __init__(self, res_id, building_id, building_name, slot_id, vehicle_size, plate, qr_code_payload):
        self.id = res_id
        self.building_id = building_id
        self.building_name = building_name
        self.slot_id = slot_id
        self.vehicle_size = vehicle_size
        self.plate = plate
        self.qr_code_payload = qr_code_payload
