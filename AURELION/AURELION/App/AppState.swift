import Foundation
import Observation

@MainActor
@Observable
final class AppState {
    var section: AppSection = .overview
    var overview: Overview?
    var errorMessage: String?
    var engineURL = UserDefaults.standard.string(forKey: "engineURL") ?? "http://127.0.0.1:8765" {
        didSet { UserDefaults.standard.set(engineURL, forKey: "engineURL") }
    }

    var isConnected: Bool { overview != nil }

    func refresh() async {
        do {
            overview = try await APIClient(baseURL: engineURL).overview()
            errorMessage = nil
        } catch {
            if Task.isCancelled { return }
            overview = nil
            errorMessage = error.localizedDescription
        }
    }

    /// Polls until the owning view's task is cancelled.
    func monitor() async {
        while !Task.isCancelled {
            await refresh()
            try? await Task.sleep(for: .seconds(3))
        }
    }
}
