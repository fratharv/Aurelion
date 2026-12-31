import SwiftUI

struct MarketLabView: View {
    @Environment(AppState.self) private var state
    @Environment(InventorService.self) private var inventor
    @State private var choice = "Close"

    private let choices = ["Close", "Daily_Return", "Volatility_5", "Momentum_5", "MA_5", "MA_10",
                           "Volume", "Volume_Change"]

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 24) {
                Text("Market Lab").font(Theme.display).foregroundStyle(Theme.navy)
                if let table = inventor.run?.table("features") {
                    Picker("Series", selection: $choice) {
                        ForEach(choices, id: \.self) { Text($0.replacingOccurrences(of: "_", with: " ")).tag($0) }
                    }
                    .frame(maxWidth: 280)
                    GlassSeriesChart(title: choice.replacingOccurrences(of: "_", with: " "),
                                     points: series(table, choice),
                                     bars: choice == "Volume" || choice.hasSuffix("Change") || choice == "Daily_Return")
                        .id(choice)
                    Text("Synthetic data from your data.py. Change its length and seed in INVENTOR.")
                        .foregroundStyle(Theme.slate)
                } else {
                    Text("Run INVENTOR once to create the market data.").foregroundStyle(Theme.slate)
                }
            }
            .padding(32)
        }
        .task(id: state.isConnected) {
            if state.isConnected { await inventor.load(state.engineURL) }
        }
    }

    private func series(_ table: ResultTable, _ column: String) -> [SeriesPoint] {
        table.values(column).enumerated().compactMap { index, cell in
            cell.number.map { SeriesPoint(id: index, value: $0) }
        }
    }
}
