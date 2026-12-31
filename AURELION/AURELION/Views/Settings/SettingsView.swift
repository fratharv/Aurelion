import SwiftUI

struct SettingsView: View {
    @Environment(AppState.self) private var state
    @State private var draft = ""

    var body: some View {
        Form {
            TextField("Engine address", text: $draft).onSubmit(apply)
            Button("Save and test connection", action: apply)
            LabeledContent("Status", value: state.isConnected ? "Connected" : "Offline")
            if let error = state.errorMessage {
                Text(error).foregroundStyle(Theme.slate)
            }
        }
        .formStyle(.grouped)
        .scrollContentBackground(.hidden)
        .onAppear { draft = state.engineURL }
    }

    private func apply() {
        state.engineURL = draft.trimmingCharacters(in: .whitespaces)
        Task { await state.refresh() }
    }
}
