import Foundation

enum Cell: Decodable {
    case number(Double), flag(Bool), text(String), empty

    init(from decoder: Decoder) throws {
        let value = try decoder.singleValueContainer()
        if value.decodeNil() { self = .empty }
        else if let flag = try? value.decode(Bool.self) { self = .flag(flag) }
        else if let number = try? value.decode(Double.self) { self = .number(number) }
        else { self = .text(try value.decode(String.self)) }
    }

    var number: Double? { if case .number(let n) = self { n } else { nil } }

    var display: String {
        switch self {
        case .number(let n):
            n == n.rounded() && abs(n) < 1e12 ? String(Int(n)) : String(format: "%.6g", n)
        case .flag(let f): f ? "Yes" : "No"
        case .text(let t): t
        case .empty: ""
        }
    }
}

struct ResultTable: Decodable, Identifiable {
    let id, title: String
    let columns: [String]
    let rows: [[Cell]]

    func values(_ column: String) -> [Cell] {
        guard let index = columns.firstIndex(of: column) else { return [] }
        return rows.map { $0[index] }
    }
}

struct InventorRun: Decodable {
    let runId, createdAt, folder, bestExpression: String
    let days, dataSeed, candidateSeed, total, valid: Int
    let validationMse, testMse, baselineMse: Double
    let tables: [ResultTable]

    func table(_ id: String) -> ResultTable? { tables.first { $0.id == id } }
}

struct LatestRun: Decodable { let run: InventorRun? }

// Property names match the engine's JSON.
struct RunRequest: Encodable {
    let days, data_seed, candidate_seed: Int
    let search: String
}
