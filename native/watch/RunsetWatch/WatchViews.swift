import SwiftUI

private let lime = Color(red: 200 / 255, green: 238 / 255, blue: 39 / 255)

struct RootView: View {
    @EnvironmentObject var store: WatchStore
    var body: some View {
        NavigationStack {
            if store.upcoming.isEmpty {
                VStack(spacing: 8) {
                    Image(systemName: "iphone").font(.title2).foregroundStyle(lime)
                    Text("Open Runset on your iPhone").font(.headline).multilineTextAlignment(.center)
                    Text("Your sessions show here once the phone has sent them.").font(.footnote).foregroundStyle(.secondary).multilineTextAlignment(.center)
                }
                .padding()
            } else {
                List {
                    ForEach(store.upcoming) { day in
                        Section(Fmt.dayTitle(day.date)) {
                            if day.items.isEmpty {
                                Text(day.rest == true ? "Rest day" : "Nothing planned").foregroundStyle(.secondary)
                            }
                            ForEach(day.items) { item in
                                NavigationLink { ItemView(item: item) } label: { ItemRow(item: item) }
                            }
                        }
                    }
                }
                .navigationTitle("Runset")
            }
        }
    }
}

struct ItemRow: View {
    let item: WItem
    var icon: String { item.k == "gym" ? "dumbbell.fill" : item.k == "run" ? "figure.run" : "sportscourt.fill" }
    var body: some View {
        HStack(spacing: 10) {
            Image(systemName: item.done == true ? "checkmark.circle.fill" : icon)
                .foregroundStyle(item.done == true ? lime : .primary)
                .frame(width: 22)
            VStack(alignment: .leading, spacing: 2) {
                Text(item.title).font(.headline).lineLimit(2)
                if let t = item.time, !t.isEmpty { Text(t).font(.footnote).foregroundStyle(.secondary) }
            }
        }
    }
}

struct ItemView: View {
    let item: WItem
    var body: some View {
        List {
            if let exs = item.exercises {
                ForEach(exs) { ex in
                    NavigationLink { ExerciseView(ex: ex) } label: {
                        VStack(alignment: .leading, spacing: 2) {
                            Text(ex.name).font(.headline).lineLimit(2)
                            Text("\(ex.sets.filter(\.done).count) of \(ex.sets.count) sets · \(ex.target)").font(.footnote).foregroundStyle(.secondary)
                        }
                    }
                }
            } else if let ph = item.phases, !ph.isEmpty {
                ForEach(Array(ph.enumerated()), id: \.offset) { _, p in
                    HStack { Text(p.l); Spacer(); Text(Fmt.clock(p.s)).monospacedDigit().foregroundStyle(.secondary) }
                }
            } else {
                Text(item.time.map { "At \($0)" } ?? "Log it in the iPhone app when you're done.").foregroundStyle(.secondary)
            }
        }
        .navigationTitle(item.title)
    }
}

struct ExerciseView: View {
    let ex: WExercise
    var body: some View {
        List {
            ForEach(Array(ex.sets.enumerated()), id: \.offset) { i, s in
                HStack {
                    Text("\(i + 1)").font(.footnote.weight(.semibold)).foregroundStyle(.secondary).frame(width: 18)
                    Text(Fmt.set(s, ex)).monospacedDigit()
                    Spacer()
                    if s.done { Image(systemName: "checkmark.circle.fill").foregroundStyle(lime) }
                }
            }
            Text("Rest \(Fmt.clock(ex.rest))").font(.footnote).foregroundStyle(.secondary)
        }
        .navigationTitle(ex.name)
    }
}
