import Foundation
import WatchConnectivity

/// Phone side of the Apple Watch link.
/// The web app hands it a JSON snapshot of today's and the next two days' sessions. That goes to the watch as the
/// application context, so the watch always ends up with the latest one, even if it was out of range when it was sent.
/// Sets ticked on the watch arrive as user info (queued and delivered by the system even if the phone app was closed),
/// are kept in UserDefaults until the web app has applied them, and a notification wakes the web app if it is open.
final class RunsetWatchLink: NSObject, WCSessionDelegate {
    static let shared = RunsetWatchLink()
    static let tickNotification = Notification.Name("RunsetWatchTick")
    private let ticksKey = "runset.watch.ticks"
    private let snapKey = "runset.watch.snap"
    private let lock = NSLock()

    func start() {
        guard WCSession.isSupported() else { return }
        let s = WCSession.default
        if s.delegate == nil { s.delegate = self }
        if s.activationState != .activated { s.activate() }
    }

    func send(snapshot json: String) {
        UserDefaults.standard.set(json, forKey: snapKey)
        push()
    }

    private func push() {
        guard WCSession.isSupported() else { return }
        let s = WCSession.default
        guard s.activationState == .activated, s.isPaired, s.isWatchAppInstalled,
              let json = UserDefaults.standard.string(forKey: snapKey) else { return }
        try? s.updateApplicationContext(["snap": json])
    }

    func pendingTicks() -> [[String: Any]] {
        lock.lock(); defer { lock.unlock() }
        return (UserDefaults.standard.array(forKey: ticksKey) as? [[String: Any]]) ?? []
    }

    func clearTicks(ids: [String]) {
        lock.lock(); defer { lock.unlock() }
        let all = (UserDefaults.standard.array(forKey: ticksKey) as? [[String: Any]]) ?? []
        UserDefaults.standard.set(all.filter { !ids.contains(($0["id"] as? String) ?? "") }, forKey: ticksKey)
    }

    private func store(tick: [String: Any]) {
        lock.lock()
        var all = (UserDefaults.standard.array(forKey: ticksKey) as? [[String: Any]]) ?? []
        all.append(tick)
        if all.count > 500 { all.removeFirst(all.count - 500) }
        UserDefaults.standard.set(all, forKey: ticksKey)
        lock.unlock()
        DispatchQueue.main.async { NotificationCenter.default.post(name: RunsetWatchLink.tickNotification, object: nil) }
    }

    // MARK: WCSessionDelegate
    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {
        if activationState == .activated { push() }
    }
    func sessionDidBecomeInactive(_ session: WCSession) {}
    func sessionDidDeactivate(_ session: WCSession) { session.activate() }
    func sessionWatchStateDidChange(_ session: WCSession) { push() }
    func session(_ session: WCSession, didReceiveUserInfo userInfo: [String: Any] = [:]) {
        if let tick = userInfo["tick"] as? [String: Any] { store(tick: tick) }
    }
    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) {
        if let tick = message["tick"] as? [String: Any] { store(tick: tick) }
    }
}
