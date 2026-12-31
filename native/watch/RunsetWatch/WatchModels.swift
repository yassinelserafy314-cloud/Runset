import Foundation

/// The snapshot the iPhone app sends (see watchDay() in index.html). Numbers are Double because the web app
/// sends plain JSON numbers; a value that doesn't fit an Int must not break the whole snapshot.
struct WSnap: Codable {
    var v: Int
    var days: [WDay]
}

struct WDay: Codable, Identifiable {
    var date: String
    var rest: Bool?
    var items: [WItem]
    var id: String { date }
}

struct WItem: Codable, Identifiable {
    var k: String            // "gym", "run" or "sport"
    var title: String
    var time: String?
    var done: Bool?
    var session: String?
    var exercises: [WExercise]?
    var phases: [WPhase]?
    var id: String { k + "|" + (session ?? "") + "|" + title }
}

struct WExercise: Codable, Identifiable {
    var id: String
    var name: String
    var target: String
    var unit: String         // "kg" or "lb"
    var rest: Double
    var kg: Bool
    var reps: Bool
    var sec: Bool
    var sets: [WSet]
}

struct WSet: Codable {
    var kg: Double?
    var reps: Double?
    var sec: Double?
    var done: Bool
}

/// A set changed on the watch, as sent to the phone (see applyWatchTick() in index.html).
/// It carries the set's state, not a toggle, so the phone can apply it twice without harm.
struct WTick: Codable {
    var id: String
    var date: String
    var ex: String
    var i: Int
    var kg: Double?
    var unit: String
    var reps: Double?
    var sec: Double?
    var done: Bool
    var at: Date
    var sent: Bool
    var key: String { "\(date)|\(ex)|\(i)" }
    /// Property-list types only, so the phone can keep it in UserDefaults; empty values are left out.
    var dict: [String: Any] {
        var d: [String: Any] = ["id": id, "date": date, "ex": ex, "i": i, "unit": unit, "done": done]
        if let kg { d["kg"] = kg }
        if let reps { d["reps"] = reps }
        if let sec { d["sec"] = sec }
        return d
    }
}

struct WPhase: Codable {
    var l: String
    var s: Double
}

enum Fmt {
    static func num(_ v: Double) -> String {
        v == v.rounded() ? String(Int(v)) : String(format: "%.1f", v)
    }
    static func clock(_ s: Double) -> String {
        let t = Int(s.rounded())
        return t >= 60 ? String(format: "%d:%02d", t / 60, t % 60) : "\(t) s"
    }
    static func set(_ s: WSet, _ ex: WExercise) -> String {
        var parts: [String] = []
        if ex.kg, let kg = s.kg { parts.append("\(num(kg)) \(ex.unit)") }
        if ex.reps, let r = s.reps { parts.append("\(num(r)) reps") }
        if ex.sec, let sc = s.sec { parts.append("\(num(sc)) s") }
        return parts.isEmpty ? ex.target : parts.joined(separator: " × ")
    }
    static let day: DateFormatter = {
        let f = DateFormatter()
        f.calendar = Calendar(identifier: .gregorian)
        f.locale = Locale(identifier: "en_US_POSIX")
        f.dateFormat = "yyyy-MM-dd"
        return f
    }()
    static func dayTitle(_ date: String) -> String {
        guard let d = day.date(from: date) else { return date }
        if Calendar.current.isDateInToday(d) { return "Today" }
        if Calendar.current.isDateInTomorrow(d) { return "Tomorrow" }
        let f = DateFormatter(); f.setLocalizedDateFormatFromTemplate("EEEE d MMM")
        return f.string(from: d)
    }
}
