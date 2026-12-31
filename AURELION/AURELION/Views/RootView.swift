import SwiftUI

enum AppSection: String, CaseIterable, Identifiable {
    case overview = "Overview", marketLab = "Market Lab"
    case inventor = "INVENTOR", simulator = "SIMULATOR", evolver = "EVOLVER", guardian = "GUARDIAN"
    case candidates = "Candidate Library", history = "Experiment History", reports = "Research Reports"
    case settings = "System Settings"

    var id: Self { self }

    var symbol: String {
        switch self {
        case .overview: "square.grid.2x2"
        case .marketLab: "chart.xyaxis.line"
        case .inventor: "function"
        case .simulator: "waveform.path.ecg"
        case .evolver: "arrow.triangle.branch"
        case .guardian: "checkmark.shield"
        case .candidates: "books.vertical"
        case .history: "clock.arrow.circlepath"
        case .reports: "doc.text"
        case .settings: "gearshape"
        }
    }

    /// Development stage that delivers this section (nil = available now).
    var stage: Int? {
        switch self {
        case .overview, .settings, .marketLab, .inventor, .simulator: nil
        case .evolver: 4
        case .guardian: 5
        case .candidates, .history, .reports: 6
        }
    }

    static let groups: [(title: String, items: [AppSection])] = [
        ("Research", [.overview, .marketLab]),
        ("Modules", [.inventor, .simulator, .evolver, .guardian]),
        ("Archive", [.candidates, .history, .reports]),
        ("System", [.settings])
    ]
}

struct RootView: View {
    @Environment(AppState.self) private var state

    var body: some View {
        @Bindable var state = state
        NavigationSplitView {
            List(selection: $state.section) {
                VStack(alignment: .leading, spacing: 2) {
                    Text("AURELION").font(.system(size: 18, weight: .semibold, design: .default)).tracking(2)
                    Text("Quantitative research").font(.caption).foregroundStyle(.secondary)
                }
                .padding(.vertical, 8)
                .selectionDisabled()

                ForEach(AppSection.groups, id: \.title) { group in
                    Section(group.title) {
                        ForEach(group.items) { item in
                            Label(item.rawValue, systemImage: item.symbol).tag(item)
                        }
                    }
                }
            }
            .navigationSplitViewColumnWidth(min: 210, ideal: 230)
            .safeAreaInset(edge: .bottom) {
                Label(state.isConnected ? "Engine connected" : "Engine offline",
                      systemImage: state.isConnected ? "circle.fill" : "circle.dashed")
                    .font(.caption)
                    .padding(.horizontal, 12).padding(.vertical, 7)
                    .glassEffect()
                    .padding(12)
            }
        } detail: {
            Group {
                switch state.section {
                case .overview: OverviewView()
                case .marketLab: MarketLabView()
                case .inventor: InventorView()
                case .simulator: SimulatorView()
                case .settings: SettingsView()
                default: PendingView(section: state.section)
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(LinearGradient(colors: [Theme.paper, Theme.mist], startPoint: .top, endPoint: .bottom))
            .navigationTitle(state.section.rawValue)
            .toolbar {
                Button("Refresh", systemImage: "arrow.clockwise") {
                    Task { await state.refresh() }
                }
            }
        }
        .task(id: state.engineURL) { await state.monitor() }
    }
}

struct PendingView: View {
    let section: AppSection

    var body: some View {
        ContentUnavailableView {
            Label(section.rawValue, systemImage: section.symbol)
        } description: {
            Text("This section is not built yet. It arrives in Stage \(section.stage ?? 0).")
        }
    }
}
