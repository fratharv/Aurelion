import AppKit
import SwiftUI

struct InventorView: View {
    @Environment(AppState.self) private var state
    @Environment(InventorService.self) private var inventor
    @State private var tableID = "inventor"

    var body: some View {
        @Bindable var inventor = inventor
        ScrollView {
            VStack(alignment: .leading, spacing: 24) {
                Text("INVENTOR").font(Theme.display).foregroundStyle(Theme.navy)

                HStack(spacing: 14) {
                    LabeledContent("Days") { TextField("Days", text: $inventor.days).frame(width: 60) }
                    LabeledContent("Data seed") { TextField("Data seed", text: $inventor.dataSeed).frame(width: 60) }
                    LabeledContent("Expression seed") {
                        TextField("Expression seed", text: $inventor.candidateSeed).frame(width: 60)
                    }
                    Picker("Search", selection: $inventor.search) {
                        Text("30 candidates").tag("standard")
                        Text("All expressions").tag("full")
                    }
                    .frame(width: 210)
                    Spacer()
                    if inventor.isRunning { ProgressView().controlSize(.small) }
                    if inventor.isRunning {
                        Button("Cancel") { Task { await inventor.cancel(state.engineURL) } }
                    }
                    Button("Generate") { Task { await inventor.generate(state.engineURL) } }
                        .buttonStyle(.glassProminent)
                        .disabled(inventor.isRunning || !state.isConnected)
                }
                .glassPanel()

                if let message = inventor.message { Text(message).foregroundStyle(Theme.slate) }

                if let run = inventor.run {
                    summary(run)
                    ParetoChart(points: candidates(run))

                    Picker("Table", selection: $tableID) {
                        ForEach(run.tables) { Text($0.title).tag($0.id) }
                    }
                    .frame(maxWidth: 320)
                    if let table = run.table(tableID) {
                        ResultTableView(table: table).id("\(run.runId)-\(table.id)")
                    }
                    Button("Show CSV files in Finder") {
                        NSWorkspace.shared.open(URL(fileURLWithPath: run.folder, isDirectory: true))
                    }
                    .buttonStyle(.glass)
                } else {
                    Text("Press Generate to create expressions.").foregroundStyle(Theme.slate)
                }
            }
            .padding(32)
        }
        .task(id: state.isConnected) {
            if state.isConnected { await inventor.load(state.engineURL) }
        }
    }

    private func summary(_ run: InventorRun) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Best expression on validation data").font(Theme.heading).foregroundStyle(Theme.navy)
            Text(run.bestExpression).font(.system(size: 18, design: .monospaced)).textSelection(.enabled)
            Text("\(run.valid) of \(run.total) valid. Validation MSE \(number(run.validationMse)).")
            Text("Holdout test MSE \(number(run.testMse)), against \(number(run.baselineMse)) for simply predicting the average. \(verdict(run))")
                .foregroundStyle(Theme.slate)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .glassPanel()
    }

    private func verdict(_ run: InventorRun) -> String {
        run.testMse < run.baselineMse
            ? "Lower than the average here, which alone does not show a real edge."
            : "It does not beat the average."
    }

    private func number(_ value: Double) -> String { String(format: "%.4g", value) }

    private func candidates(_ run: InventorRun) -> [CandidatePoint] {
        guard let t = run.table("inventor") else { return [] }
        let names = t.values("Candidate"), expressions = t.values("Expression")
        let scores = t.values("Complexity_Score"), errors = t.values("Validation_MSE")
        let status = t.values("Selection_Status")
        return t.rows.indices.compactMap { i in
            guard let x = scores[i].number, let y = errors[i].number, y > 0 else { return nil }
            return CandidatePoint(id: names[i].display, expression: expressions[i].display,
                                  complexity: x, mse: y, pareto: status[i].display == "PARETO_OPTIMAL")
        }
    }
}
