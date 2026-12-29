import SwiftUI

struct ContentView: View {
    @StateObject private var viewModel = DriverPortalViewModel()
    @State private var inputPlate: String = "GJ01AB1234"
    @State private var selectedHubForBooking: ParkingHub? = nil

    var body: some View {
        NavigationView {
            VStack {
                // Vehicle Class Selector
                Picker("Vehicle Class", selection: $viewModel.selectedSize) {
                    Text("Small (S)").tag("S")
                    Text("Medium (M)").tag("M")
                    Text("Large (L)").tag("L")
                }
                .pickerStyle(SegmentedPickerStyle())
                .padding(.horizontal)
                .onChange(of: viewModel.selectedSize) { _ in
                    viewModel.refreshStatus()
                }

                // Facility Cards List
                if viewModel.isLoading {
                    ProgressView("Connecting to SmartPark...")
                        .padding()
                } else if let err = viewModel.errorMessage {
                    Text(err)
                        .foregroundColor(.red)
                        .padding()
                } else {
                    List(viewModel.hubs) { hub in
                        VStack(alignment: .leading, spacing: 8) {
                            HStack {
                                Text(hub.name)
                                    .font(.headline)
                                Spacer()
                                Text(hub.tag)
                                    .font(.caption)
                                    .foregroundColor(.cyan)
                            }
                            Text("📍 \(String(format: "%.1f", hub.distance)) km  |  ⏱️ \(hub.duration) mins drive")
                                .font(.subheadline)
                                .foregroundColor(.secondary)

                            HStack {
                                Text("\(hub.compatibleAvailable) Available")
                                    .font(.callout)
                                    .bold()
                                    .foregroundColor(.green)
                                Spacer()
                                Button("Reserve VIP Spot") {
                                    selectedHubForBooking = hub
                                }
                                .buttonStyle(.borderedProminent)
                            }
                        }
                        .padding(.vertical, 4)
                    }
                    .listStyle(InsetGroupedListStyle())
                }
            }
            .navigationTitle("🍎 SmartPark iOS")
            .onAppear {
                viewModel.refreshStatus()
            }
            .sheet(item: $selectedHubForBooking) { hub in
                VStack(spacing: 16) {
                    Text("Reserve Spot in \(hub.name)")
                        .font(.title3).bold()
                    TextField("License Plate Number", text: $inputPlate)
                        .textFieldStyle(RoundedBorderTextFieldStyle())
                        .padding()
                    Button("Confirm VIP Pass") {
                        viewModel.reserveSpot(hub: hub, plate: inputPlate)
                        selectedHubForBooking = nil
                    }
                    .buttonStyle(.borderedProminent)
                }
                .padding()
                .presentationDetents([.height(250)])
            }
            .sheet(item: $viewModel.activeReservation) { res in
                QrPassView(reservation: res)
            }
        }
    }
}
