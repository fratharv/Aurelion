import SwiftUI

/// Editorial section: a fine rule, a heading, then open content.
struct EditorialSection<Content: View>: View {
    let title: String
    @ViewBuilder let content: Content

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Divider()
            Text(title).font(Theme.heading).foregroundStyle(Theme.navy)
            content
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct Metric: View {
    let label: String
    let value: String

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(value).font(Theme.figure).foregroundStyle(Theme.navy)
            Text(label).font(.callout).foregroundStyle(Theme.slate)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .accessibilityElement(children: .combine)
    }
}
