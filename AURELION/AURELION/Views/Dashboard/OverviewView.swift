import SwiftUI

struct OverviewView: View {
    @Environment(AppState.self) private var state

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 32) {
                VStack(alignment: .leading, spacing: 6) {
                    Text("Research overview").font(Theme.display).foregroundStyle(Theme.navy)
                    Text(status).foregroundStyle(Theme.slate).textSelection(.enabled)
                }
                if let data = state.overview { content(data) }
            }
            .padding(40)
            .frame(maxWidth: 1000, alignment: .leading)
            .frame(maxWidth: .infinity)
        }
    }

    private var status: String {
        if let data = state.overview { return "Engine \(data.version) is running locally." }
        let reason = state.errorMessage.map { " (\($0))" } ?? ""
        return "Engine offline\(reason) In Terminal, run ./run.sh inside the PythonEngine folder."
    }

    @ViewBuilder
    private func content(_ data: Overview) -> some View {
        HStack(alignment: .top) {
            Metric(label: "Total experiments", value: data.totals.experiments.formatted())
            Metric(label: "Candidates generated", value: data.totals.candidates.formatted())
            Metric(label: "Candidates validated", value: data.totals.validated.formatted())
        }

        EditorialSection(title: "Research architecture") {
            ArchitectureView(modules: data.modules)
        }

        HStack(alignment: .top, spacing: 32) {
            EditorialSection(title: "Research environment") {
                Text(data.environment.name)
                Text("\(data.environment.observations.formatted()) observations, seed \(String(data.environment.seed))")
                    .foregroundStyle(Theme.slate)
            }
            EditorialSection(title: "Latest experiment") {
                if let latest = data.latestExperiment {
                    row(latest)
                } else {
                    Text("No experiments yet.").foregroundStyle(Theme.slate)
                }
            }
        }

        EditorialSection(title: "Best validated candidate") {
            if let best = data.bestCandidate {
                Text(best.expression).font(Theme.formula).textSelection(.enabled)
                Text("Fitness \(format(best.fitness)), Sharpe \(format(best.sharpe))")
                    .foregroundStyle(Theme.slate)
            } else {
                Text("No candidate has passed validation.").foregroundStyle(Theme.slate)
            }
        }

        EditorialSection(title: "Recent activity") {
            if data.recent.isEmpty {
                Text("Completed experiments will appear here.").foregroundStyle(Theme.slate)
            }
            ForEach(data.recent) { row($0) }
        }
    }

    private func row(_ item: Overview.Experiment) -> some View {
        HStack {
            Text(item.environment)
            Spacer()
            Text("\(item.status), \(item.createdAt)").foregroundStyle(Theme.slate).monospacedDigit()
        }
    }

    private func format(_ value: Double?) -> String {
        value.map { $0.formatted(.number.precision(.fractionLength(2))) } ?? "not available"
    }
}
