import SwiftUI

let lime = Color(red: 200 / 255, green: 238 / 255, blue: 39 / 255)

struct RootView: View {
    @EnvironmentObject var store: WatchStore
    @StateObject private var rest = RestTimer.shared
    var body: some View {
        ZStack {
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
                                    NavigationLink { ItemView(date: day.date, itemId: item.id) } label: { ItemRow(item: item) }
                                }
                            }
                        }
                    }
                    .navigationTitle("Runset")
                }
            }
            if rest.end != nil { RestView(rest: rest) }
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
    @EnvironmentObject var store: WatchStore
    let date: String
    let itemId: String
    @ObservedObject private var run = RunWorkout.shared
    @State private var showRun = false
    var body: some View {
        let item = store.item(date: date, id: itemId)
        List {
            if let exs = item?.exercises {
                ForEach(exs) { ex in
                    NavigationLink { ExerciseView(date: date, exId: ex.id) } label: {
                        HStack {
                            VStack(alignment: .leading, spacing: 2) {
                                Text(ex.name).font(.headline).lineLimit(2)
                                Text("\(ex.sets.filter(\.done).count) of \(ex.sets.count) sets · \(ex.target)").font(.footnote).foregroundStyle(.secondary)
                            }
                            Spacer(minLength: 4)
                            if !ex.sets.isEmpty && ex.sets.allSatisfy(\.done) { Image(systemName: "checkmark.circle.fill").foregroundStyle(lime) }
                        }
                    }
                }
            } else if item?.k == "run" {
                Button {
                    if let it = item, !run.active { run.start(phases: it.phases ?? [], title: it.title) }
                    showRun = true
                } label: {
                    Label(run.active ? "Back to your run" : "Start run", systemImage: "figure.run").font(.headline).frame(maxWidth: .infinity)
                }
                .tint(lime)
                .foregroundStyle(.black)
                .buttonStyle(.borderedProminent)
                ForEach(Array((item?.phases ?? []).enumerated()), id: \.offset) { _, p in
                    HStack { Text(p.l); Spacer(); Text(Fmt.clock(p.s)).monospacedDigit().foregroundStyle(.secondary) }
                }
            } else {
                Text(item?.time.map { "At \($0)" } ?? "Log it in the iPhone app when you're done.").foregroundStyle(.secondary)
            }
        }
        .navigationTitle(item?.title ?? "")
        .fullScreenCover(isPresented: $showRun) { RunView(run: run) { showRun = false } }
    }
}

/// One exercise: tap a set to check the weight and reps, then Done. Done starts the rest timer.
struct ExerciseView: View {
    @EnvironmentObject var store: WatchStore
    let date: String
    let exId: String
    @State private var editing: Int?
    var body: some View {
        let ex = store.exercise(date: date, id: exId)
        List {
            if let ex {
                ForEach(Array(ex.sets.enumerated()), id: \.offset) { i, s in
                    Button { editing = i } label: {
                        HStack {
                            Text("\(i + 1)").font(.footnote.weight(.semibold)).foregroundStyle(.secondary).frame(width: 18)
                            Text(Fmt.set(s, ex)).monospacedDigit()
                            Spacer()
                            Image(systemName: s.done ? "checkmark.circle.fill" : "circle")
                                .foregroundStyle(s.done ? lime : .secondary)
                        }
                    }
                    .accessibilityLabel("Set \(i + 1), \(Fmt.set(s, ex))\(s.done ? ", done" : "")")
                }
                Text("Rest \(Fmt.clock(ex.rest))").font(.footnote).foregroundStyle(.secondary)
            }
        }
        .navigationTitle(ex?.name ?? "")
        .sheet(item: Binding(get: { editing.map { SetRef(index: $0) } }, set: { editing = $0?.index })) { ref in
            if let ex { SetSheet(date: date, ex: ex, index: ref.index) { editing = nil } }
        }
    }
}

struct SetRef: Identifiable { let index: Int; var id: Int { index } }

/// Weight and reps (or seconds) for one set, with - and + buttons, then Done.
struct SetSheet: View {
    @EnvironmentObject var store: WatchStore
    let date: String
    let ex: WExercise
    let index: Int
    let close: () -> Void
    @State private var kg: Double = 0
    @State private var reps: Double = 0
    @State private var sec: Double = 0
    @State private var ready = false

    var kgStep: Double { ex.unit == "lb" ? 5 : 2.5 }
    var current: WSet { index < ex.sets.count ? ex.sets[index] : WSet(kg: nil, reps: nil, sec: nil, done: false) }

    var body: some View {
        ScrollView {
            VStack(spacing: 8) {
                Text("Set \(index + 1) of \(ex.sets.count)").font(.footnote).foregroundStyle(.secondary)
                if ex.kg { Stepper(value: $kg, in: 0...500, step: kgStep) { Text("\(Fmt.num(kg)) \(ex.unit)").font(.title3.weight(.semibold)).monospacedDigit() } }
                if ex.reps { Stepper(value: $reps, in: 0...100, step: 1) { Text("\(Fmt.num(reps)) reps").font(.title3.weight(.semibold)).monospacedDigit() } }
                if ex.sec { Stepper(value: $sec, in: 0...600, step: 5) { Text("\(Fmt.num(sec)) s").font(.title3.weight(.semibold)).monospacedDigit() } }
                Button {
                    store.tick(date: date, exId: ex.id, index: index, kg: ex.kg ? kg : nil, reps: ex.reps ? reps : nil, sec: ex.sec ? sec : nil, done: true)
                    RestTimer.shared.start(seconds: ex.rest, label: ex.name)
                    close()
                } label: { Text("Done").font(.headline).frame(maxWidth: .infinity) }
                .tint(lime)
                .foregroundStyle(.black)
                .buttonStyle(.borderedProminent)
                if current.done {
                    Button("Mark not done") {
                        store.tick(date: date, exId: ex.id, index: index, kg: nil, reps: nil, sec: nil, done: false)
                        close()
                    }
                    .foregroundStyle(.secondary)
                }
            }
        }
        .navigationTitle(ex.name)
        .onAppear {
            guard !ready else { return }
            ready = true
            kg = current.kg ?? 0
            reps = current.reps ?? Double(Int(ex.target.prefix { $0.isNumber }) ?? 0)
            sec = current.sec ?? 0
        }
    }
}

/// Full-screen rest countdown: a lime ring, +15 s and Skip.
struct RestView: View {
    @ObservedObject var rest: RestTimer
    var body: some View {
        TimelineView(.periodic(from: .now, by: 1)) { ctx in
            let left = max(0, (rest.end ?? ctx.date).timeIntervalSince(ctx.date))
            VStack(spacing: 6) {
                Text("Rest").font(.footnote).foregroundStyle(.secondary)
                ZStack {
                    Circle().stroke(lime.opacity(0.25), lineWidth: 8)
                    Circle().trim(from: 0, to: rest.total > 0 ? left / rest.total : 0)
                        .stroke(lime, style: StrokeStyle(lineWidth: 8, lineCap: .round))
                        .rotationEffect(.degrees(-90))
                    Text(left > 0 ? Fmt.clock(left.rounded(.up)) : "Go").font(.title2.weight(.semibold)).monospacedDigit()
                }
                .frame(width: 96, height: 96)
                HStack {
                    Button("+15 s") { rest.add(15) }
                    Button("Skip") { rest.stop() }
                }
                .font(.footnote)
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(Color.black)
            .onChange(of: ctx.date) { _, now in rest.tick(now: now) }
        }
    }
}
