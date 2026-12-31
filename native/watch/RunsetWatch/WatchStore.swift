import Foundation
import WatchConnectivity

/// Keeps the latest snapshot from the iPhone (also saved, so the app opens with it even when the phone is away).
final class WatchStore: NSObject, ObservableObject, WCSessionDelegate {
    static let shared = WatchStore()
    @Published private(set) var snap: WSnap?
    private let snapKey = "runset.snap"

    override init() {
        super.init()
        if let json = UserDefaults.standard.string(forKey: snapKey) { decode(json, save: false) }
        if WCSession.isSupported() {
            WCSession.default.delegate = self
            WCSession.default.activate()
        }
    }

    /// Today and the days after it that the phone sent. Empty when the snapshot is older than everything in it.
    var upcoming: [WDay] {
        let today = Fmt.day.string(from: Date())
        return (snap?.days ?? []).filter { $0.date >= today }
    }

    private func decode(_ json: String, save: Bool) {
        guard let data = json.data(using: .utf8), let s = try? JSONDecoder().decode(WSnap.self, from: data) else { return }
        DispatchQueue.main.async {
            self.snap = s
            if save { UserDefaults.standard.set(json, forKey: self.snapKey) }
        }
    }

    // MARK: WCSessionDelegate
    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {
        if let json = session.receivedApplicationContext["snap"] as? String { decode(json, save: true) }
    }
    func session(_ session: WCSession, didReceiveApplicationContext applicationContext: [String: Any]) {
        if let json = applicationContext["snap"] as? String { decode(json, save: true) }
    }
}
