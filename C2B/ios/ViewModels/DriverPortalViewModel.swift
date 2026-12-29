import Foundation
import Combine

@MainActor
class DriverPortalViewModel: ObservableObject {
    @Published var selectedSize: String = "M"
    @Published var hubs: [ParkingHub] = []
    @Published var isLoading: Bool = false
    @Published var activeReservation: Reservation? = nil
    @Published var errorMessage: String? = nil

    func refreshStatus() {
        isLoading = true
        errorMessage = nil
        Task {
            do {
                self.hubs = try await ApiService.shared.fetchStatus(vehicleSize: selectedSize)
                self.isLoading = false
            } catch {
                self.errorMessage = "Server offline. Ensure Flask API is running."
                self.isLoading = false
            }
        }
    }

    func reserveSpot(hub: ParkingHub, plate: String) {
        let slotId = "\(hub.id)-\(selectedSize)1"
        Task {
            do {
                if let res = try await ApiService.shared.reserveSlot(
                    buildingId: hub.id,
                    slotId: slotId,
                    vehicleSize: selectedSize,
                    plate: plate
                ) {
                    self.activeReservation = res
                    self.refreshStatus()
                }
            } catch {
                self.errorMessage = "Reservation failed. Please try again."
            }
        }
    }
}
