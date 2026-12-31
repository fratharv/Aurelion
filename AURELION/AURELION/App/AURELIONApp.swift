import SwiftUI

@main
struct AURELIONApp: App {
    @State private var state = AppState()

    @State private var inventor = InventorService()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(state)
                .environment(inventor)
                .frame(minWidth: 960, minHeight: 640)
                .preferredColorScheme(.light)
                .tint(Theme.blue)
        }
        .defaultSize(width: 1200, height: 800)
    }
}
