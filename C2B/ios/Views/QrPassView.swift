import SwiftUI

struct QrPassView: View {
    let reservation: Reservation
    @Environment(\.dismiss) var dismiss

    var body: some View {
        NavigationView {
            VStack(spacing: 20) {
                Text("🎉 VIP GATE PASS")
                    .font(.title2)
                    .bold()
                    .foregroundColor(.green)

                VStack(alignment: .leading, spacing: 12) {
                    HStack {
                        Text("Building:")
                        Spacer()
                        Text(reservation.buildingName).bold()
                    }
                    HStack {
                        Text("Slot Bay:")
                        Spacer()
                        Text(reservation.slotId).bold().foregroundColor(.cyan)
                    }
                    HStack {
                        Text("License Plate:")
                        Spacer()
                        Text(reservation.plate).bold()
                    }
                    HStack {
                        Text("Pass ID:")
                        Spacer()
                        Text(reservation.id).font(.caption).monospaced()
                    }
                }
                .padding()
                .background(Color.secondary.opacity(0.15))
                .cornerRadius(12)

                Image(systemName: "qrcode")
                    .resizable()
                    .aspectRatio(contentMode: .fit)
                    .frame(width: 150, height: 150)
                    .padding()
                    .foregroundColor(.accentColor)

                Text("Present QR or Plate at Gate Camera")
                    .font(.caption)
                    .foregroundColor(.gray)

                Spacer()
            }
            .padding()
            .navigationTitle("Gate Pass")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Done") { dismiss() }
                }
            }
        }
    }
}
