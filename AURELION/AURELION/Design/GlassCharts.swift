import Charts
import SwiftUI

struct SeriesPoint: Identifiable {
    let id: Int
    let value: Double
}

struct GlassSeriesChart: View {
    let title: String
    let points: [SeriesPoint]
    var bars = false
    @State private var selected: Int?

    private var nearest: SeriesPoint? {
        guard let selected else { return nil }
        return points.min { abs($0.id - selected) < abs($1.id - selected) }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(title).font(Theme.heading).foregroundStyle(Theme.navy)
            Chart {
                ForEach(points) { p in
                    if bars {
                        BarMark(x: .value("Row", p.id), y: .value(title, p.value))
                            .foregroundStyle(Theme.blue.gradient)
                    } else {
                        LineMark(x: .value("Row", p.id), y: .value(title, p.value))
                            .lineStyle(StrokeStyle(lineWidth: 2.5, lineCap: .round))
                            .foregroundStyle(Theme.blue)
                            .shadow(color: Theme.sky, radius: 4, y: 4)
                    }
                }
                if let nearest {
                    RuleMark(x: .value("Row", nearest.id)).foregroundStyle(Theme.sky)
                    PointMark(x: .value("Row", nearest.id), y: .value(title, nearest.value))
                        .symbol { GlassBead() }
                        .annotation(position: .top, overflowResolution: .init(x: .fit, y: .fit)) {
                            GlassCallout(text: "Day \(nearest.id + 1): \(String(format: "%.5g", nearest.value))")
                        }
                }
            }
            .chartXSelection(value: $selected)
            .chartYScale(domain: .automatic(includesZero: bars))
            .chartXAxisLabel("Day")
            .frame(height: 220)
        }
        .glassPanel()
    }
}

struct CandidatePoint: Identifiable {
    let id, expression: String
    let complexity, mse: Double
    let pareto: Bool
}

/// Validation error against complexity; the pointer snaps to the nearest candidate.
struct ParetoChart: View {
    let points: [CandidatePoint]
    @State private var hovered: CandidatePoint?

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Error against complexity").font(Theme.heading).foregroundStyle(Theme.navy)
            Text(hovered.map { "\($0.id): \($0.expression)" } ?? "Point at a candidate. Dark dots are Pareto-optimal.")
                .font(Theme.formula).lineLimit(1)
            Chart {
                ForEach(points) { p in
                    PointMark(x: .value("Complexity", p.complexity), y: .value("Validation MSE", p.mse))
                        .foregroundStyle(p.pareto ? Theme.navy : Theme.sky)
                }
                if let h = hovered {
                    PointMark(x: .value("Complexity", h.complexity), y: .value("Validation MSE", h.mse))
                        .symbol { GlassBead() }
                        .annotation(position: .top, overflowResolution: .init(x: .fit, y: .fit)) {
                            GlassCallout(text: "MSE \(String(format: "%.4g", h.mse))")
                        }
                }
            }
            .chartXScale(domain: .automatic(includesZero: false))
            .chartXAxisLabel("Complexity score")
            .chartYAxisLabel("Validation MSE (log)")
            .chartYScale(type: .log)
            .chartOverlay { proxy in
                GeometryReader { geometry in
                    Rectangle().fill(.clear).contentShape(Rectangle())
                        .onContinuousHover { phase in
                            guard case .active(let location) = phase, let anchor = proxy.plotFrame else {
                                hovered = nil
                                return
                            }
                            let origin = geometry[anchor].origin
                            func distance(_ p: CandidatePoint) -> CGFloat {
                                guard let x = proxy.position(forX: p.complexity),
                                      let y = proxy.position(forY: p.mse) else { return .infinity }
                                return hypot(x + origin.x - location.x, y + origin.y - location.y)
                            }
                            hovered = points.min { distance($0) < distance($1) }
                        }
                }
            }
            .frame(height: 260)
        }
        .glassPanel()
    }
}
