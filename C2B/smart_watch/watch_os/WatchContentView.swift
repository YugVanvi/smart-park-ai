import SwiftUI

struct WatchContentView: View {
    @State private var spotsAvailable = 12
    @State private var showQrPass = false

    var body: some View {
        VStack(spacing: 8) {
            Text("🚗 SmartPark AI")
                .font(.headline)
                .foregroundColor(.cyan)

            Text("\(spotsAvailable) Spots Available")
                .font(.subheadline)
                .foregroundColor(.green)

            Button(action: {
                showQrPass.toggle()
            }) {
                Text("Show Pass")
            }
            .sheet(isPresented: $showQrPass) {
                VStack {
                    Image(systemName: "qrcode")
                        .resizable()
                        .frame(width: 80, height: 80)
                    Text("Slot Bay A-M1")
                        .font(.caption)
                }
            }
        }
        .task {
            if let count = try? await WatchApiService.shared.fetchQuickStatus() {
                spotsAvailable = count
            }
        }
    }
}
