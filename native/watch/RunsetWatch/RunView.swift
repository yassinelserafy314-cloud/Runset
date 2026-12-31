import SwiftUI

/// The run screen: current interval with its countdown, what's next, heart rate, distance and total time,
/// Pause and Finish. Shown full screen so it can't be swiped away by accident.
struct RunView: View {
    @ObservedObject var run: RunWorkout
    let close: () -> Void
    @State private var askEnd = false

    var body: some View {
        Group {
            switch run.state {
            case .starting:
                ProgressView("Starting…")
            case .running, .paused:
                live
            case .saving:
                ProgressView("Saving…")
            case .saved, .failed, .idle:
                done
            }
        }
    }

    private var live: some View {
        ScrollView {
            VStack(spacing: 6) {
                if let p = run.current {
                    Text(run.state == .paused ? "Paused" : p.l).font(.headline).foregroundStyle(lime).lineLimit(2)
                    Text(Fmt.clock(run.phaseLeft.rounded(.up))).font(.system(size: 44, weight: .semibold, design: .rounded)).monospacedDigit()
                    if let n = run.next {
                        Text("Next: \(n.l) \(Fmt.clock(n.s))").font(.footnote).foregroundStyle(.secondary).lineLimit(1)
                    } else {
                        Text("Last interval").font(.footnote).foregroundStyle(.secondary)
                    }
                } else {
                    Text(run.state == .paused ? "Paused" : run.phases.isEmpty ? "Run" : "Intervals done").font(.headline).foregroundStyle(lime)
                    Text(Fmt.clock(run.elapsed)).font(.system(size: 44, weight: .semibold, design: .rounded)).monospacedDigit()
                    if !run.phases.isEmpty { Text("Tap Finish when you stop.").font(.footnote).foregroundStyle(.secondary) }
                }
                HStack(spacing: 14) {
                    Label(run.heartRate.map { "\(Int($0.rounded()))" } ?? "--", systemImage: "heart.fill")
                        .foregroundStyle(.red)
                    Text(String(format: "%.2f km", run.meters / 1000))
                    if run.current != nil { Text(Fmt.clock(run.elapsed)).foregroundStyle(.secondary) }
                }
                .font(.footnote.monospacedDigit())
                HStack {
                    if run.state == .paused {
                        Button { run.resume() } label: { Image(systemName: "play.fill") }.tint(lime).accessibilityLabel("Resume")
                    } else {
                        Button { run.pause() } label: { Image(systemName: "pause.fill") }.accessibilityLabel("Pause")
                    }
                    Button("Finish") { askEnd = true }.tint(.red)
                }
                .padding(.top, 4)
            }
        }
        .confirmationDialog("Finish this run?", isPresented: $askEnd) {
            Button("Save run") { run.finish() }
            Button("Discard", role: .destructive) { run.discard(); close() }
            Button("Keep going", role: .cancel) {}
        }
    }

    private var done: some View {
        ScrollView {
            VStack(spacing: 8) {
                Image(systemName: run.state == .saved ? "checkmark.circle.fill" : "exclamationmark.triangle.fill")
                    .font(.title).foregroundStyle(run.state == .saved ? lime : .yellow)
                if run.state == .saved {
                    Text("\(Fmt.clock(run.elapsed)) · \(String(format: "%.2f km", run.meters / 1000))").font(.headline).monospacedDigit()
                }
                Text(run.message).font(.footnote).foregroundStyle(.secondary).multilineTextAlignment(.center)
                Button("Done") { run.reset(); close() }
            }
            .padding(.horizontal, 4)
        }
    }
}
