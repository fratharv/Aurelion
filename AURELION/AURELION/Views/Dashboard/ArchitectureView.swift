import SwiftUI

/// The research pipeline, in execution order.
struct ArchitectureView: View {
    let modules: [Overview.Module]

    var body: some View {
        HStack(alignment: .top, spacing: 12) {
            ForEach(Array(modules.enumerated()), id: \.element.id) { index, module in
                VStack(alignment: .leading, spacing: 4) {
                    Rectangle()
                        .fill(module.ready ? Theme.blue : Theme.steel.opacity(0.35))
                        .frame(height: 3)
                    Text(module.name).font(.system(.body, design: .serif).weight(.semibold))
                        .foregroundStyle(Theme.navy)
                    Text(module.role).font(.callout).foregroundStyle(Theme.slate)
                    Text(module.ready ? "Ready" : "Stage \(module.stage)")
                        .font(.caption).foregroundStyle(Theme.steel)
                }
                .frame(maxWidth: .infinity, alignment: .leading)

                if index < modules.count - 1 {
                    Image(systemName: "chevron.right").foregroundStyle(Theme.steel)
                        .accessibilityHidden(true)
                }
            }
        }
        .padding(16)
        .background(Theme.mist, in: RoundedRectangle(cornerRadius: 12))
    }
}
