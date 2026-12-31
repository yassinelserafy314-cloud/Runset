import Foundation
import UserNotifications
import WatchKit

/// The rest timer after a set. While the app is on screen it counts down and taps the wrist at the end.
/// A local notification is scheduled too, so the watch still taps you when your wrist is down and the app is asleep.
final class RestTimer: ObservableObject {
    static let shared = RestTimer()
    @Published private(set) var end: Date?
    @Published private(set) var total: Double = 0
    @Published private(set) var label = ""
    private var tapped = false
    private let noteId = "runset-rest"

    func start(seconds: Double, label: String) {
        guard seconds > 0 else { return }
        total = seconds
        self.label = label
        end = Date().addingTimeInterval(seconds)
        tapped = false
        schedule()
    }

    func add(_ seconds: Double) {
        guard let e = end else { return }
        end = e.addingTimeInterval(seconds)
        total += seconds
        tapped = false
        schedule()
    }

    func stop() {
        end = nil
        UNUserNotificationCenter.current().removePendingNotificationRequests(withIdentifiers: [noteId])
    }

    /// Called every second by the timer screen. Taps the wrist once when time is up (only if that was just now,
    /// so coming back to the app much later doesn't buzz), then closes the timer.
    func tick(now: Date) {
        guard let e = end, now >= e else { return }
        if !tapped {
            tapped = true
            if now.timeIntervalSince(e) < 3 { WKInterfaceDevice.current().play(.notification) }
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { [weak self] in
                if let s = self, let e2 = s.end, Date() >= e2 { s.stop() }
            }
        }
    }

    private func schedule() {
        guard let e = end else { return }
        let c = UNUserNotificationCenter.current()
        c.removePendingNotificationRequests(withIdentifiers: [noteId])
        c.requestAuthorization(options: [.alert, .sound]) { ok, _ in
            guard ok else { return }
            let content = UNMutableNotificationContent()
            content.title = "Rest over"
            content.body = self.label.isEmpty ? "Time for your next set." : "Next set: \(self.label)"
            content.sound = .default
            let secs = max(1, e.timeIntervalSinceNow)
            c.add(UNNotificationRequest(identifier: self.noteId, content: content,
                                        trigger: UNTimeIntervalNotificationTrigger(timeInterval: secs, repeats: false)))
        }
    }
}
