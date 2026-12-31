import SwiftUI

/// Runset on Apple Watch. Step 1: shows the sessions the iPhone app sent (today, and the next two days).
@main
struct RunsetWatchApp: App {
    @StateObject private var store = WatchStore.shared
    var body: some Scene {
        WindowGroup {
            RootView().environmentObject(store)
        }
    }
}
