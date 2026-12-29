import Foundation

class ApiService {
    static let shared = ApiService()
    private let baseURL = "http://127.0.0.1:5000/api"

    func fetchStatus(vehicleSize: String = "M") async throws -> [ParkingHub] {
        guard let url = URL(string: "\(baseURL)/status?size=\(vehicleSize)") else {
            throw URLError(.badURL)
        }

        let (data, _) = try await URLSession.shared.data(from: url)
        let json = try JSONSerialization.jsonObject(with: data) as? [String: Any]

        var hubs: [ParkingHub] = []
        if let success = json?["success"] as? Bool, success,
           let buildings = json?["buildings"] as? [String: [String: Any]] {
            for (key, dict) in buildings {
                let hub = ParkingHub(
                    id: key,
                    name: dict["name"] as? String ?? "",
                    tag: dict["tag"] as? String ?? "",
                    distance: dict["distance"] as? Double ?? 0.0,
                    duration: dict["duration"] as? Int ?? 0,
                    compatibleAvailable: dict["compatible_available"] as? Int ?? 0
                )
                hubs.append(hub)
            }
        }
        return hubs.sorted { $0.id < $1.id }
    }

    func reserveSlot(buildingId: String, slotId: String, vehicleSize: String, plate: String) async throws -> Reservation? {
        guard let url = URL(string: "\(baseURL)/reserve") else { throw URLError(.badURL) }
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")

        let body: [String: String] = [
            "building_id": buildingId,
            "slot_id": slotId,
            "vehicle_size": vehicleSize,
            "plate": plate
        ]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)

        let (data, _) = try await URLSession.shared.data(for: request)
        let json = try JSONSerialization.jsonObject(with: data) as? [String: Any]

        if let success = json?["success"] as? Bool, success,
           let resDict = json?["reservation"] as? [String: Any] {
            return Reservation(
                id: resDict["id"] as? String ?? "",
                buildingId: resDict["building_id"] as? String ?? "",
                buildingName: resDict["building_name"] as? String ?? "",
                slotId: resDict["slot_id"] as? String ?? "",
                vehicleSize: resDict["vehicle_size"] as? String ?? "",
                plate: resDict["plate"] as? String ?? "",
                qrCodePayload: resDict["qr_code_payload"] as? String ?? ""
            )
        }
        return nil
    }
}
