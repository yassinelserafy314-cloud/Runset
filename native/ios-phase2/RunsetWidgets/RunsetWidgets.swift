import WidgetKit
import SwiftUI

// Today's summary, written by the app (RunsetNativePlugin.setWidget) into the shared App Group.
struct Snap: Codable {
    struct Next: Codable { var title: String; var kind: String?; var time: String?; var detail: String? }
    struct Ready: Codable { var score: Int?; var zone: String?; var title: String }
    var date: String
    var next: Next?
    var done: Int
    var total: Int
    var ready: Ready?
    var streak: String?
    var level: Int?
    var xpLeft: Int?
    var allDone: Bool?
    var rest: Bool?
}

enum Store {
    static let group = "group.fit.runset.app"
    static func load() -> Snap? {
        guard let s = UserDefaults(suiteName: group)?.string(forKey: "snap"), let d = s.data(using: .utf8) else { return nil }
        return try? JSONDecoder().decode(Snap.self, from: d)
    }
    static func todayKey(_ date: Date = Date()) -> String {
        let f = DateFormatter(); f.calendar = Calendar(identifier: .gregorian); f.locale = Locale(identifier: "en_US_POSIX"); f.dateFormat = "yyyy-MM-dd"
        return f.string(from: date)
    }
}

struct Entry: TimelineEntry { let date: Date; let snap: Snap? }

struct Provider: TimelineProvider {
    func placeholder(in context: Context) -> Entry { Entry(date: Date(), snap: .sample) }
    func getSnapshot(in context: Context, completion: @escaping (Entry) -> Void) { completion(Entry(date: Date(), snap: Store.load() ?? .sample)) }
    func getTimeline(in context: Context, completion: @escaping (Timeline<Entry>) -> Void) {
        let now = Date()
        // Refresh just after midnight so yesterday's plan is never shown as today's.
        let midnight = Calendar.current.startOfDay(for: now.addingTimeInterval(86400)).addingTimeInterval(60)
        completion(Timeline(entries: [Entry(date: now, snap: Store.load())], policy: .after(min(midnight, now.addingTimeInterval(3600)))))
    }
}

extension Snap {
    static let sample = Snap(date: Store.todayKey(), next: .init(title: "Gym A · Full body", kind: "gym", time: "7:30", detail: "5 exercises · 50 min"),
                             done: 0, total: 2, ready: .init(score: 74, zone: "Green", title: "Ready to push today"), streak: "3 sessions in a row", level: 4, xpLeft: 280, allDone: false, rest: false)
    var isToday: Bool { date == Store.todayKey() }
}

let lime = Color(red: 0.78, green: 0.93, blue: 0.15)
let limeInk = Color(red: 0.29, green: 0.37, blue: 0.0)
func zoneColor(_ s: Int?) -> Color {
    guard let s else { return .secondary }
    return s >= 67 ? Color(red: 0.18, green: 0.66, blue: 0.31) : s >= 34 ? Color(red: 0.91, green: 0.71, blue: 0.09) : Color(red: 0.84, green: 0.27, blue: 0.2)
}

struct Ring: View {
    let score: Int?; let size: CGFloat
    var body: some View {
        ZStack {
            Circle().stroke(Color.secondary.opacity(0.2), lineWidth: size * 0.12)
            Circle().trim(from: 0, to: CGFloat(score ?? 0) / 100).stroke(zoneColor(score), style: StrokeStyle(lineWidth: size * 0.12, lineCap: .round)).rotationEffect(.degrees(-90))
            Text(score.map(String.init) ?? "–").font(.system(size: size * 0.32, weight: .heavy, design: .rounded)).monospacedDigit()
        }.frame(width: size, height: size)
    }
}

struct Stale: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text("RUNSET").font(.caption2.weight(.heavy)).foregroundStyle(limeInk)
            Spacer()
            Text("Open Runset to see today’s plan").font(.subheadline.weight(.semibold))
        }.frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct SmallView: View {
    let s: Snap
    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack(alignment: .top) {
                Text("TODAY").font(.caption2.weight(.heavy)).foregroundStyle(.secondary)
                Spacer()
                if let r = s.ready, r.score != nil { Ring(score: r.score, size: 30) }
            }
            Spacer(minLength: 0)
            if s.allDone == true {
                Text("All done").font(.headline.weight(.heavy))
                Text("Nice work today").font(.caption).foregroundStyle(.secondary)
            } else if let n = s.next {
                if let t = n.time { Text(t).font(.caption.weight(.bold)).foregroundStyle(limeInk) }
                Text(n.title).font(.headline.weight(.heavy)).lineLimit(2).minimumScaleFactor(0.8)
            } else {
                Text(s.rest == true ? "Rest day" : "Nothing planned").font(.headline.weight(.heavy))
                Text("Recovery is part of the plan").font(.caption).foregroundStyle(.secondary).lineLimit(2)
            }
            if s.total > 0 { Text("\(s.done) of \(s.total) done").font(.caption2.weight(.semibold)).foregroundStyle(.secondary) }
        }.frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct MediumView: View {
    let s: Snap
    var body: some View {
        HStack(spacing: 14) {
            VStack(spacing: 6) {
                Ring(score: s.ready?.score, size: 58)
                Text(s.ready?.zone ?? "Check in").font(.caption2.weight(.bold)).foregroundStyle(.secondary)
            }
            VStack(alignment: .leading, spacing: 4) {
                Text(s.ready?.title ?? "How are you today?").font(.caption.weight(.semibold)).foregroundStyle(.secondary).lineLimit(1)
                if s.allDone == true {
                    Text("All done today").font(.headline.weight(.heavy))
                } else if let n = s.next {
                    Text(n.title).font(.headline.weight(.heavy)).lineLimit(2).minimumScaleFactor(0.8)
                    Text([n.time, n.detail].compactMap { $0 }.joined(separator: " · ")).font(.caption).foregroundStyle(.secondary).lineLimit(1)
                } else {
                    Text(s.rest == true ? "Rest day" : "Nothing planned").font(.headline.weight(.heavy))
                }
                Spacer(minLength: 0)
                HStack(spacing: 6) {
                    if s.total > 0 { Text("\(s.done)/\(s.total) done").font(.caption2.weight(.bold)) }
                    if let st = s.streak { Text("· " + st).font(.caption2).foregroundStyle(.secondary).lineLimit(1) }
                }
            }
            Spacer(minLength: 0)
        }
    }
}

struct RectView: View {
    let s: Snap
    var body: some View {
        VStack(alignment: .leading, spacing: 1) {
            if s.allDone == true { Text("All done today").font(.headline) }
            else if let n = s.next { Text(n.title).font(.headline).lineLimit(1); if let t = n.time { Text(t).font(.caption) } }
            else { Text(s.rest == true ? "Rest day" : "Runset").font(.headline) }
            if let r = s.ready, let sc = r.score { Text("Readiness \(sc)%").font(.caption) }
        }
    }
}

struct RunsetTodayWidgetView: View {
    @Environment(\.widgetFamily) var family
    let entry: Entry
    var body: some View {
        Group {
            if let s = entry.snap, s.isToday {
                switch family {
                case .systemMedium: MediumView(s: s)
                case .accessoryRectangular: RectView(s: s)
                case .accessoryCircular:
                    if let sc = s.ready?.score { Gauge(value: Double(sc), in: 0...100) { Text("RDY") } currentValueLabel: { Text("\(sc)") }.gaugeStyle(.accessoryCircular) }
                    else { Text("\(s.done)/\(s.total)").font(.headline) }
                default: SmallView(s: s)
                }
            } else {
                if family == .accessoryRectangular || family == .accessoryCircular { Text("Runset").font(.headline) } else { Stale() }
            }
        }
        .containerBackground(for: .widget) {
            if family == .accessoryRectangular || family == .accessoryCircular { Color.clear }
            else { LinearGradient(colors: [lime.opacity(0.28), Color(.systemBackground)], startPoint: .topLeading, endPoint: .bottomTrailing) }
        }
    }
}

struct RunsetTodayWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "RunsetToday", provider: Provider()) { RunsetTodayWidgetView(entry: $0) }
            .configurationDisplayName("Today")
            .description("Today’s session, your readiness and your streak.")
            .supportedFamilies([.systemSmall, .systemMedium, .accessoryRectangular, .accessoryCircular])
    }
}
