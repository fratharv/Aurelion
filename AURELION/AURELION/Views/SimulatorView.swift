import SwiftUI
import Charts

private struct SimRequest: Encodable {
    let candidate, market: String
    let rows, seed: Int
    let cost: Double
}
private struct SimRow: Decodable, Identifiable {
    let name: String
    let totalReturn, annualizedReturn, sharpe, maxDrawdown, volatility, turnover: Double
    let sortino, winRate, profitFactor: Double?
    var id: String { name }
}
private struct SimResult: Decodable {
    let expression: String
    let results: [SimRow]
    let equity, drawdown: [Double]
}

struct SimulatorView: View {
    @Environment(AppState.self) private var state
    @State private var run: InventorRun?
    @State private var candidate = ""
    @State private var market = "random"
    @State private var rows = 1000
    @State private var seed = 7
    @State private var cost = 0.001
    @State private var result: SimResult?
    @State private var message: String?
    @State private var busy = false

    private var names: [String] {
        run?.table("inventor")?.values("Candidate").map(\.display) ?? []
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                HStack {
                    Picker("Candidate", selection: $candidate) {
                        ForEach(names, id: \.self) { Text($0) }
                    }
                    Picker("Market", selection: $market) {
                        ForEach(["random", "drift", "momentum", "reversion", "highvol", "shock", "planted"], id: \.self) { Text($0) }
                    }
                }
                HStack {
                    TextField("Rows", value: $rows, format: .number)
                    TextField("Seed", value: $seed, format: .number.grouping(.never))
                    TextField("Cost", value: $cost, format: .number.precision(.fractionLength(0...4)))
                    Button("Simulate") { Task { await simulate() } }
                        .disabled(busy || candidate.isEmpty)
                }
                if names.isEmpty { Text("Generate candidates in INVENTOR first.") }
                if let message { Text(message).foregroundStyle(.secondary) }
                if let result {
                    Text(result.expression).font(.body.monospaced()).textSelection(.enabled)
                    chart("Equity (growth of 1)", result.equity)
                    chart("Drawdown", result.drawdown)
                    ScrollView(.horizontal) { table(result.results) }
                }
            }
            .padding(32)
        }
        .task {
            do {
                let latest: LatestRun = try await APIClient(baseURL: state.engineURL).get("inventor/latest")
                run = latest.run
                candidate = names.first ?? ""
            } catch { message = error.localizedDescription }
        }
    }

    private func chart(_ title: String, _ values: [Double]) -> some View {
        VStack(alignment: .leading) {
            Text(title).font(.headline)
            Chart(Array(values.enumerated()), id: \.offset) { point in
                LineMark(x: .value("Day", point.offset), y: .value(title, point.element))
            }
            .chartYScale(domain: .automatic(includesZero: false))
            .frame(height: 180)
        }
    }

    private func table(_ rows: [SimRow]) -> some View {
        let pct = { (v: Double?) in v?.formatted(.percent.precision(.fractionLength(1))) ?? "n/a" }
        let dec = { (v: Double?) in v?.formatted(.number.precision(.fractionLength(2))) ?? "n/a" }
        return Grid(alignment: .trailing, horizontalSpacing: 18, verticalSpacing: 8) {
            GridRow {
                ForEach(["Strategy", "Total", "Annual", "Sharpe", "Sortino", "Max DD", "Vol", "Turnover", "Win", "Profit factor"], id: \.self) {
                    Text($0).bold()
                }
            }
            Divider()
            ForEach(rows) { r in
                GridRow {
                    Text(r.name)
                    Text(pct(r.totalReturn)); Text(pct(r.annualizedReturn))
                    Text(dec(r.sharpe)); Text(dec(r.sortino))
                    Text(pct(r.maxDrawdown)); Text(pct(r.volatility))
                    Text(dec(r.turnover)); Text(pct(r.winRate)); Text(dec(r.profitFactor))
                }
                .monospacedDigit()
            }
        }
    }

    private func simulate() async {
        busy = true
        message = nil
        defer { busy = false }
        do {
            let body = SimRequest(candidate: candidate, market: market, rows: rows, seed: seed, cost: cost)
            result = try await APIClient(baseURL: state.engineURL).post("simulate", body: body)
        } catch {
            result = nil
            message = error.localizedDescription
        }
    }
}
