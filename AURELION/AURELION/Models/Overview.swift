import Foundation

struct Overview: Decodable {
    struct Totals: Decodable { let experiments, candidates, validated: Int }
    struct MarketEnvironment: Decodable { let name: String; let observations, seed: Int }
    struct Experiment: Decodable, Identifiable {
        let id, createdAt, environment, status: String
        let seed: Int
    }
    struct Candidate: Decodable {
        let id, expression: String
        let fitness, sharpe: Double?
    }
    struct Module: Decodable, Identifiable {
        let name, role: String
        let stage: Int
        let ready: Bool
        var id: String { name }
    }

    let version: String
    let totals: Totals
    let environment: MarketEnvironment
    let latestExperiment: Experiment?
    let bestCandidate: Candidate?
    let recent: [Experiment]
    let modules: [Module]
}
