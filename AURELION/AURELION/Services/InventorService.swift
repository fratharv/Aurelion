import Foundation
import Observation

@MainActor
@Observable
final class InventorService {
    var days = "100"
    var dataSeed = "42"
    var candidateSeed = "42"
    var search = "standard"
    var run: InventorRun?
    var isRunning = false
    var message: String?
    private var activeID: String?

    private struct Job: Decodable { let id: String }
    private struct Status: Decodable { let state: String; let error: String? }
    private struct Empty: Encodable {}

    func cancel(_ url: String) async {
        guard let id = activeID else { return }
        do {
            let _: Status = try await APIClient(baseURL: url).post("runs/\(id)/cancel", body: Empty())
        } catch {
            message = error.localizedDescription
        }
    }

    func load(_ url: String) async {
        do {
            let latest: LatestRun = try await APIClient(baseURL: url).get("inventor/latest")
            run = latest.run
        } catch {
            message = error.localizedDescription
        }
    }

    func generate(_ url: String) async {
        guard let d = Int(days), (40...5000).contains(d),
              let a = UInt32(dataSeed), let b = UInt32(candidateSeed) else {
            message = "Days must be 40 to 5000, and seeds whole numbers from 0."
            return
        }
        isRunning = true
        message = nil
        defer { isRunning = false; activeID = nil }
        do {
            let body = RunRequest(days: d, data_seed: Int(a), candidate_seed: Int(b), search: search)
            let client = APIClient(baseURL: url)
            let job: Job = try await client.post("runs", body: body)
            activeID = job.id
            var status: Status
            repeat {
                try await Task.sleep(for: .seconds(1))
                status = try await client.get("runs/\(job.id)")
            } while ["queued", "running", "paused"].contains(status.state)
            if status.state == "completed" {
                await load(url)
            } else {
                message = status.error ?? "Run \(status.state)."
            }
        } catch {
            message = error.localizedDescription
        }
    }
}
