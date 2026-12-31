import SwiftUI

/// Light blue Liquid Glass panel with a lit top edge and soft depth.
struct GlassPanel: ViewModifier {
    func body(content: Content) -> some View {
        let shape = RoundedRectangle(cornerRadius: 20, style: .continuous)
        content
            .padding(18)
            .background {
                shape.fill(LinearGradient(colors: [.white.opacity(0.9), Theme.sky.opacity(0.35)],
                                          startPoint: .topLeading, endPoint: .bottomTrailing))
            }
            .glassEffect(.regular.tint(Theme.sky.opacity(0.18)), in: shape)
            .overlay {
                shape.strokeBorder(LinearGradient(colors: [.white, Theme.sky.opacity(0.4)],
                                                  startPoint: .top, endPoint: .bottom))
                    .allowsHitTesting(false)
            }
            .shadow(color: Theme.blue.opacity(0.18), radius: 14, y: 8)
    }
}

extension View {
    func glassPanel() -> some View { modifier(GlassPanel()) }
}

/// The 3D pointer bead used on every chart.
struct GlassBead: View {
    var body: some View {
        Circle()
            .fill(RadialGradient(colors: [.white, Theme.sky, Theme.blue],
                                 center: UnitPoint(x: 0.35, y: 0.3), startRadius: 0, endRadius: 12))
            .overlay(Circle().strokeBorder(.white.opacity(0.85), lineWidth: 1))
            .frame(width: 17, height: 17)
            .shadow(color: Theme.blue.opacity(0.55), radius: 5, y: 4)
    }
}

struct GlassCallout: View {
    let text: String

    var body: some View {
        Text(text)
            .font(.caption.monospacedDigit()).foregroundStyle(Theme.navy)
            .padding(.horizontal, 10).padding(.vertical, 6)
            .glassEffect(.regular.tint(Theme.sky.opacity(0.35)))
    }
}
