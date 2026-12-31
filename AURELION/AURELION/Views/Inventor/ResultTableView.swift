import SwiftUI

struct ResultTableView: View {
    let table: ResultTable

    private struct Column: Identifiable { let id: Int; let name: String }
    private struct Row: Identifiable { let id: Int; let cells: [Cell] }

    @State private var search = ""
    @State private var sortColumn = -1
    @State private var ascending = true
    @State private var selection: Int?

    private var columns: [Column] {
        table.columns.enumerated().map { Column(id: $0.offset, name: $0.element) }
    }

    private var rows: [Row] {
        var result = table.rows.enumerated().map { Row(id: $0.offset, cells: $0.element) }
        if !search.isEmpty {
            result = result.filter { row in
                row.cells.contains { $0.display.localizedCaseInsensitiveContains(search) }
            }
        }
        if sortColumn >= 0 {
            result.sort { a, b in
                let x = a.cells[sortColumn], y = b.cells[sortColumn]
                // Blank values always go last.
                if case .empty = x { return false }
                if case .empty = y { return true }
                let less: Bool, more: Bool
                if let m = x.number, let n = y.number {
                    (less, more) = (m < n, m > n)
                } else {
                    let order = x.display.localizedStandardCompare(y.display)
                    (less, more) = (order == .orderedAscending, order == .orderedDescending)
                }
                return ascending ? less : more
            }
        }
        return result
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                TextField("Search", text: $search).frame(maxWidth: 240)
                Picker("Sort by", selection: $sortColumn) {
                    Text("Original order").tag(-1)
                    ForEach(columns) { Text($0.name).tag($0.id) }
                }
                .frame(maxWidth: 260)
                Toggle("Ascending", isOn: $ascending)
                Spacer()
                Text("\(rows.count) rows").foregroundStyle(Theme.slate)
            }

            Table(rows, selection: $selection) {
                TableColumnForEach(columns) { (column: Column) in
                    TableColumn(column.name) { (row: Row) in
                        Text(row.cells[column.id].display)
                            .font(.system(size: 12, design: .monospaced))
                            .help(row.cells[column.id].display)
                    }
                    .width(min: 90, ideal: ["Expression", "Equation"].contains(column.name) ? 340 : 130)
                }
            }
            .scrollContentBackground(.hidden)
            .background(.white.opacity(0.75), in: RoundedRectangle(cornerRadius: 12))
            .frame(height: 380)

            if let selection, table.rows.indices.contains(selection) {
                ForEach(columns) { column in
                    LabeledContent(column.name, value: table.rows[selection][column.id].display)
                        .textSelection(.enabled)
                }
            }
        }
        .glassPanel()
    }
}
