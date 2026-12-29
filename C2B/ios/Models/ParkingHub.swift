import Foundation

struct ParkingHub: Identifiable, Codable {
    let id: String
    let name: String
    let tag: String
    let distance: Double
    let duration: Int
    let compatibleAvailable: Int

    enum CodingKeys: String, CodingKey {
        case id
        case name
        case tag
        case distance
        case duration
        case compatibleAvailable = "compatible_available"
    }
}

struct Reservation: Identifiable, Codable {
    let id: String
    let buildingId: String
    let buildingName: String
    let slotId: String
    let vehicleSize: String
    let plate: String
    let qrCodePayload: String

    enum CodingKeys: String, CodingKey {
        case id
        case buildingId = "building_id"
        case buildingName = "building_name"
        case slotId = "slot_id"
        case vehicleSize = "vehicle_size"
        case plate
        case qrCodePayload = "qr_code_payload"
    }
}
