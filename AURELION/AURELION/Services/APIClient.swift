import Foundation

struct APIClient {
    enum Failure: LocalizedError {
        case badURL, badStatus(Int), rejected(String)
        var errorDescription: String? {
            switch self {
            case .badURL: "Use a local address such as http://127.0.0.1:8765."
            case .badStatus(let code): "The engine returned HTTP status \(code). Check the Terminal log."
            case .rejected(let reason): reason
            }
        }
    }

    // Declared outside the generic functions, as Swift requires.
    private struct Problem: Decodable { let detail: String }

    let baseURL: String

    func overview() async throws -> Overview {
        try await send(try request("overview"))
    }

    func get<T: Decodable>(_ path: String) async throws -> T {
        try await send(try request(path))
    }

    func post<Body: Encodable, T: Decodable>(_ path: String, body: Body) async throws -> T {
        var message = try request(path)
        message.httpMethod = "POST"
        message.setValue("application/json", forHTTPHeaderField: "Content-Type")
        message.httpBody = try JSONEncoder().encode(body)
        return try await send(message)
    }

    private func request(_ path: String) throws -> URLRequest {
        // Only this Mac: AURELION never sends data elsewhere.
        guard let base = URL(string: baseURL), base.scheme == "http",
              ["127.0.0.1", "localhost"].contains(base.host() ?? "") else { throw Failure.badURL }
        var request = URLRequest(url: base.appendingPathComponent(path))
        request.timeoutInterval = 30
        // The engine writes a new token at each start.
        let file = URL.applicationSupportDirectory.appending(path: "AURELION/token")
        if let token = try? String(contentsOf: file, encoding: .utf8) {
            request.setValue(token, forHTTPHeaderField: "X-Aurelion-Token")
        }
        return request
    }

    private func send<T: Decodable>(_ request: URLRequest) async throws -> T {
        let (data, response) = try await URLSession.shared.data(for: request)
        let status = (response as? HTTPURLResponse)?.statusCode ?? 0
        guard status == 200 else {
            if let problem = try? JSONDecoder().decode(Problem.self, from: data) {
                throw Failure.rejected(problem.detail)
            }
            throw Failure.badStatus(status)
        }
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return try decoder.decode(T.self, from: data)
    }
}
