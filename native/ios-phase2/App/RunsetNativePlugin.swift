import Foundation
import UIKit
import Capacitor
import WidgetKit
import UserNotifications
#if canImport(ActivityKit)
import ActivityKit
#endif

/// Bridge for the parts of Runset that only the iPhone can do:
/// - setWidget: saves today's summary for the Home and Lock Screen widgets (shared App Group) and refreshes them.
/// - shareImage: the iPhone share sheet for a session card (Instagram, Messages, Save Image).
/// - liveStart / liveUpdate / liveEnd: the workout timer as a Live Activity on the Lock Screen and Dynamic Island,
///   plus local alerts at each phase end so the phone still tells you when rest is over while it is locked.
///   The activity asks Apple for a push token and hands it to the web app ("liveToken" event), so the server can move
///   the Lock Screen to the next interval while the app is asleep (an app can't update a Live Activity on a schedule itself).
@objc(RunsetNativePlugin)
public class RunsetNativePlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "RunsetNativePlugin"
    public let jsName = "RunsetNative"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "setWidget", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "liveStart", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "liveUpdate", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "liveEnd", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "shareImage", returnType: CAPPluginReturnPromise),
    ]

    static let appGroup = "group.fit.runset.app"
    private var tokenTask: Task<Void, Never>? = nil
    static let alertPrefix = "rs-timer-"

    @objc func setWidget(_ call: CAPPluginCall) {
        guard let json = call.getString("json"), let defaults = UserDefaults(suiteName: Self.appGroup) else {
            call.reject("No widget data"); return
        }
        defaults.set(json, forKey: "snap")
        WidgetCenter.shared.reloadAllTimelines()
        call.resolve()
    }

    private func date(_ call: CAPPluginCall, _ key: String) -> Date? {
        guard let ms = call.getDouble(key) else { return nil }
        return Date(timeIntervalSince1970: ms / 1000)
    }

    private func scheduleAlerts(_ call: CAPPluginCall) {
        let center = UNUserNotificationCenter.current()
        center.getPendingNotificationRequests { reqs in
            center.removePendingNotificationRequests(withIdentifiers: reqs.map { $0.identifier }.filter { $0.hasPrefix(Self.alertPrefix) })
            guard let alerts = call.getArray("alerts") as? [[String: Any]] else { return }
            for (i, a) in alerts.prefix(60).enumerated() {
                guard let ms = a["at"] as? Double else { continue }
                let fire = Date(timeIntervalSince1970: ms / 1000)
                let wait = fire.timeIntervalSinceNow
                if wait < 1 { continue }
                let content = UNMutableNotificationContent()
                content.title = (a["title"] as? String) ?? "Runset"
                content.body = (a["body"] as? String) ?? ""
                content.sound = .default
                if #available(iOS 15.0, *) { content.interruptionLevel = .timeSensitive }
                let trigger = UNTimeIntervalNotificationTrigger(timeInterval: wait, repeats: false)
                center.add(UNNotificationRequest(identifier: Self.alertPrefix + String(i), content: content, trigger: trigger))
            }
        }
    }

    private func clearAlerts() {
        let center = UNUserNotificationCenter.current()
        center.getPendingNotificationRequests { reqs in
            center.removePendingNotificationRequests(withIdentifiers: reqs.map { $0.identifier }.filter { $0.hasPrefix(Self.alertPrefix) })
        }
        center.getDeliveredNotifications { list in
            center.removeDeliveredNotifications(withIdentifiers: list.map { $0.request.identifier }.filter { $0.hasPrefix(Self.alertPrefix) })
        }
    }

    @objc func liveStart(_ call: CAPPluginCall) {
        scheduleAlerts(call)
        #if canImport(ActivityKit)
        if #available(iOS 16.2, *) {
            guard ActivityAuthorizationInfo().areActivitiesEnabled else { call.resolve(["live": false]); return }
            let state = RunsetTimerAttributes.ContentState(
                label: call.getString("label") ?? "Timer",
                startedAt: date(call, "startedAt") ?? Date(),
                endsAt: date(call, "endsAt") ?? Date().addingTimeInterval(60),
                next: call.getString("next") ?? "",
                step: call.getString("step") ?? "")
            Task {
                for a in Activity<RunsetTimerAttributes>.activities { await a.end(nil, dismissalPolicy: .immediate) }
                do {
                    let attrs = RunsetTimerAttributes(title: call.getString("title") ?? "Workout")
                    let content = ActivityContent(state: state, staleDate: state.endsAt.addingTimeInterval(120))
                    let act: Activity<RunsetTimerAttributes>
                    do { act = try Activity.request(attributes: attrs, content: content, pushType: .token) }
                    catch { act = try Activity.request(attributes: attrs, content: content, pushType: nil) }
                    self.watchToken(act)
                    call.resolve(["live": true])
                } catch {
                    call.resolve(["live": false, "error": error.localizedDescription])
                }
            }
            return
        }
        #endif
        call.resolve(["live": false])
    }

    @objc func liveUpdate(_ call: CAPPluginCall) {
        if call.getArray("alerts") != nil { scheduleAlerts(call) }
        #if canImport(ActivityKit)
        if #available(iOS 16.2, *) {
            let state = RunsetTimerAttributes.ContentState(
                label: call.getString("label") ?? "Timer",
                startedAt: date(call, "startedAt") ?? Date(),
                endsAt: date(call, "endsAt") ?? Date().addingTimeInterval(60),
                next: call.getString("next") ?? "",
                step: call.getString("step") ?? "")
            Task {
                for a in Activity<RunsetTimerAttributes>.activities {
                    await a.update(ActivityContent(state: state, staleDate: state.endsAt.addingTimeInterval(120)))
                }
                call.resolve()
            }
            return
        }
        #endif
        call.resolve()
    }

    #if canImport(ActivityKit)
    @available(iOS 16.2, *)
    private func watchToken(_ act: Activity<RunsetTimerAttributes>) {
        tokenTask?.cancel()
        tokenTask = Task { [weak self] in
            for await data in act.pushTokenUpdates {
                let hex = data.map { String(format: "%02x", $0) }.joined()
                self?.notifyListeners("liveToken", data: ["token": hex])
            }
        }
    }
    #endif

    @objc func liveEnd(_ call: CAPPluginCall) {
        clearAlerts()
        tokenTask?.cancel(); tokenTask = nil
        #if canImport(ActivityKit)
        if #available(iOS 16.2, *) {
            Task {
                for a in Activity<RunsetTimerAttributes>.activities { await a.end(nil, dismissalPolicy: .immediate) }
                call.resolve()
            }
            return
        }
        #endif
        call.resolve()
    }

    @objc func shareImage(_ call: CAPPluginCall) {
        guard let b64 = call.getString("data"), let data = Data(base64Encoded: b64), let img = UIImage(data: data) else {
            call.reject("No image"); return
        }
        DispatchQueue.main.async {
            guard let host = self.bridge?.viewController else { call.reject("No view"); return }
            let vc = UIActivityViewController(activityItems: [img], applicationActivities: nil)
            if let pop = vc.popoverPresentationController {
                pop.sourceView = host.view
                pop.sourceRect = CGRect(x: host.view.bounds.midX, y: host.view.bounds.maxY - 80, width: 1, height: 1)
            }
            vc.completionWithItemsHandler = { _, done, _, _ in call.resolve(["shared": done]) }
            host.present(vc, animated: true)
        }
    }
}
