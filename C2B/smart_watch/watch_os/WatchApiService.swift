import Foundation

class WatchApiService {
    static let shared = WatchApiService()
    private let baseURL = "http://127.0.0.1:5000/api"

    func fetchQuickStatus() async throws -> Int {
        guard let url = URL(string: "\(baseURL)/status?size=M") else { return 0 }
        let (data, _) = try await URLSession.shared.data(from: url)
        let json = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        
        var totalAvailable = 0
        if let buildings = json?["buildings"] as? [String: [String: Any]] {
            for (_, bDict) in buildings {
                if let count = bDict["compatible_available"] as? Int {
                    totalAvailable += count
                }
            }
        }
        return totalAvailable
    }
}
