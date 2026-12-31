import Foundation
import WatchConnectivity

/// Keeps the latest snapshot from the iPhone (also saved, so the app opens with it even when the phone is away),
/// and sends sets ticked on the watch back to the phone.
///
/// A tick is sent with transferUserInfo: the system queues it and delivers it even if the phone app is closed or
/// out of range. Until the phone's next snapshot shows the tick, the watch keeps it in `pending` and lays it over any
/// snapshot that arrives, so a snapshot sent just before the phone applied the tick can't undo it on the watch.
final class WatchStore: NSObject, ObservableObject, WCSessionDelegate {
    static let shared = WatchStore()
    @Published private(set) var snap: WSnap?
    private var pending: [String: WTick] = [:]
    private let snapKey = "runset.snap", pendingKey = "runset.pending"

    override init() {
        super.init()
        if let data = UserDefaults.standard.data(forKey: pendingKey),
           let p = try? JSONDecoder().decode([String: WTick].self, from: data) { pending = p }
        if let json = UserDefaults.standard.string(forKey: snapKey),
           let data = json.data(using: .utf8), let s = try? JSONDecoder().decode(WSnap.self, from: data) { snap = merge(s) }
        #if targetEnvironment(simulator)
        if snap == nil, let data = WatchSample.json().data(using: .utf8), let s = try? JSONDecoder().decode(WSnap.self, from: data) { snap = s }
        #endif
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

    func item(date: String, id: String) -> WItem? {
        snap?.days.first { $0.date == date }?.items.first { $0.id == id }
    }

    func exercise(date: String, id: String) -> WExercise? {
        snap?.days.first { $0.date == date }?.items.first { $0.k == "gym" }?.exercises?.first { $0.id == id }
    }

    /// A set changed on the watch: show it at once, keep it until the phone confirms it, and send it.
    func tick(date: String, exId: String, index: Int, kg: Double?, reps: Double?, sec: Double?, done: Bool) {
        guard var s = snap, let unit = exercise(date: date, id: exId)?.unit else { return }
        var t = WTick(id: UUID().uuidString, date: date, ex: exId, i: index, kg: kg, unit: unit, reps: reps, sec: sec, done: done, at: Date(), sent: false)
        apply(t, to: &s)
        if send(t) { t.sent = true }
        pending[t.key] = t
        savePending()
        setSnap(s)
    }

    @discardableResult private func send(_ t: WTick) -> Bool {
        guard WCSession.isSupported(), WCSession.default.activationState == .activated else { return false }
        WCSession.default.transferUserInfo(["tick": t.dict])
        return true
    }

    private func sendUnsent() {
        var changed = false
        for (k, t) in pending where !t.sent {
            if send(t) { pending[k]?.sent = true; changed = true }
        }
        if changed { savePending() }
    }

    @discardableResult private func apply(_ t: WTick, to s: inout WSnap) -> WSet? {
        guard let di = s.days.firstIndex(where: { $0.date == t.date }),
              let ii = s.days[di].items.firstIndex(where: { $0.k == "gym" }),
              var exs = s.days[di].items[ii].exercises,
              let ei = exs.firstIndex(where: { $0.id == t.ex }), t.i < exs[ei].sets.count else { return nil }
        let before = exs[ei].sets[t.i]
        exs[ei].sets[t.i] = WSet(kg: t.kg ?? before.kg, reps: t.reps ?? before.reps, sec: t.sec ?? before.sec, done: t.done)
        s.days[di].items[ii].exercises = exs
        return before
    }

    /// Lays ticks the phone hasn't confirmed over a snapshot from the phone; forgets the confirmed and the old ones.
    private func merge(_ s0: WSnap) -> WSnap {
        var s = s0
        let cutoff = Date().addingTimeInterval(-24 * 3600)
        for (k, t) in pending {
            if t.at < cutoff { pending[k] = nil; continue }
            if t.sent, let ex = s.days.first(where: { $0.date == t.date })?.items.first(where: { $0.k == "gym" })?.exercises?.first(where: { $0.id == t.ex }),
               t.i < ex.sets.count, ex.sets[t.i].done == t.done {
                pending[k] = nil
                continue
            }
            apply(t, to: &s)
        }
        savePending()
        return s
    }

    private func setSnap(_ s: WSnap) {
        snap = s
        if let data = try? JSONEncoder().encode(s), let json = String(data: data, encoding: .utf8) {
            UserDefaults.standard.set(json, forKey: snapKey)
        }
    }

    private func savePending() {
        if let data = try? JSONEncoder().encode(pending) { UserDefaults.standard.set(data, forKey: pendingKey) }
    }

    private func received(_ json: String) {
        guard let data = json.data(using: .utf8), let s = try? JSONDecoder().decode(WSnap.self, from: data) else { return }
        DispatchQueue.main.async { self.setSnap(self.merge(s)) }
    }

    // MARK: WCSessionDelegate (called on a background queue)
    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {
        if let json = session.receivedApplicationContext["snap"] as? String { received(json) }
        DispatchQueue.main.async { self.sendUnsent() }
    }
    func session(_ session: WCSession, didReceiveApplicationContext applicationContext: [String: Any]) {
        if let json = applicationContext["snap"] as? String { received(json) }
    }
}
