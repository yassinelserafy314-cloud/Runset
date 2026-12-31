import Foundation
import HealthKit
import WatchKit

/// A run/walk on the watch: a running workout in Apple Health, with the plan's intervals.
/// The workout session keeps the app running with the wrist down, so the watch taps you at every change
/// (a rising tap when a run starts, a falling one for a walk, a success tap when the intervals are done).
/// Heart rate and distance come from the watch. When you finish, the run is saved to Apple Health; the iPhone app
/// already turns running workouts from Apple Health into the day's run (applyRuns in index.html), so nothing else is sent.
final class RunWorkout: NSObject, ObservableObject, HKWorkoutSessionDelegate, HKLiveWorkoutBuilderDelegate {
    static let shared = RunWorkout()
    enum State { case idle, starting, running, paused, saving, saved, failed }

    @Published private(set) var state: State = .idle
    @Published private(set) var phaseIndex = 0
    @Published private(set) var phaseLeft: Double = 0
    @Published private(set) var elapsed: Double = 0
    @Published private(set) var heartRate: Double?
    @Published private(set) var meters: Double = 0
    @Published private(set) var message = ""
    private(set) var phases: [WPhase] = []
    private(set) var title = ""

    private let health = HKHealthStore()
    private var session: HKWorkoutSession?
    private var builder: HKLiveWorkoutBuilder?
    private var timer: Timer?
    private var lastPhase = -1

    var current: WPhase? { phaseIndex < phases.count ? phases[phaseIndex] : nil }
    var next: WPhase? { phaseIndex + 1 < phases.count ? phases[phaseIndex + 1] : nil }
    var active: Bool { state == .running || state == .paused }

    func start(phases: [WPhase], title: String) {
        guard !active, state != .starting, state != .saving else { return }
        self.phases = phases.filter { $0.s > 0 }
        self.title = title
        phaseIndex = 0; phaseLeft = self.phases.first?.s ?? 0; elapsed = 0; meters = 0; heartRate = nil; lastPhase = -1; message = ""
        state = .starting
        guard HKHealthStore.isHealthDataAvailable() else { fail("Apple Health isn't available on this watch."); return }
        let share: Set<HKSampleType> = [HKObjectType.workoutType()]
        var read: Set<HKObjectType> = [HKObjectType.workoutType()]
        for id in [HKQuantityTypeIdentifier.heartRate, .activeEnergyBurned, .distanceWalkingRunning] {
            if let t = HKObjectType.quantityType(forIdentifier: id) { read.insert(t) }
        }
        health.requestAuthorization(toShare: share, read: read) { [weak self] _, _ in
            DispatchQueue.main.async { self?.begin() }
        }
    }

    private func begin() {
        let config = HKWorkoutConfiguration()
        config.activityType = .running
        config.locationType = .outdoor
        do {
            let s = try HKWorkoutSession(healthStore: health, configuration: config)
            let b = s.associatedWorkoutBuilder()
            b.dataSource = HKLiveWorkoutDataSource(healthStore: health, workoutConfiguration: config)
            s.delegate = self
            b.delegate = self
            session = s
            builder = b
            let now = Date()
            s.startActivity(with: now)
            b.beginCollection(withStart: now) { [weak self] ok, _ in
                DispatchQueue.main.async {
                    guard let self = self else { return }
                    if ok { self.state = .running; self.startTimer(); self.update() }
                    else { self.fail("The run didn't start. Check that Runset may use Apple Health: Settings > Health on your watch.") }
                }
            }
        } catch {
            fail("The run didn't start. \(error.localizedDescription)")
        }
    }

    func pause() { if state == .running { session?.pause() } }
    func resume() { if state == .paused { session?.resume() } }

    /// Ends the run and saves it to Apple Health.
    func finish() {
        guard active, let s = session, let b = builder else { return }
        state = .saving
        timer?.invalidate()
        let end = Date()
        s.end()
        b.endCollection(withEnd: end) { [weak self] _, _ in
            b.finishWorkout { workout, error in
                DispatchQueue.main.async {
                    guard let self = self else { return }
                    self.session = nil
                    self.builder = nil
                    if workout != nil {
                        self.state = .saved
                        self.message = "Saved to Apple Health. The iPhone app logs it as today's run when Apple Health is connected (You > Settings)."
                    } else {
                        self.fail("The run couldn't be saved to Apple Health. \(error?.localizedDescription ?? "")")
                    }
                }
            }
        }
    }

    /// Ends the run without saving it.
    func discard() {
        timer?.invalidate()
        session?.end()
        builder?.discardWorkout()
        session = nil
        builder = nil
        state = .idle
    }

    func reset() { if !active && state != .saving && state != .starting { state = .idle } }

    private func fail(_ text: String) {
        timer?.invalidate()
        message = text
        state = .failed
    }

    private func startTimer() {
        timer?.invalidate()
        let t = Timer(timeInterval: 0.5, repeats: true) { [weak self] _ in self?.update() }
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    /// Works out the current interval from the workout's elapsed time (which leaves out paused time).
    private func update() {
        guard let b = builder, active else { return }
        elapsed = b.elapsedTime(at: Date())
        var t = 0.0, idx = phases.count, left = 0.0
        for (i, p) in phases.enumerated() {
            if elapsed < t + p.s { idx = i; left = t + p.s - elapsed; break }
            t += p.s
        }
        phaseIndex = idx
        phaseLeft = left
        if idx != lastPhase {
            lastPhase = idx
            if !phases.isEmpty { tap(for: idx) }
        }
    }

    private func tap(for idx: Int) {
        let d = WKInterfaceDevice.current()
        if idx >= phases.count { d.play(.success); return }
        let l = phases[idx].l.lowercased()
        d.play(l.contains("run") || l.contains("jog") ? .start : .stop)
    }

    // MARK: HKWorkoutSessionDelegate
    func workoutSession(_ workoutSession: HKWorkoutSession, didChangeTo toState: HKWorkoutSessionState, from fromState: HKWorkoutSessionState, date: Date) {
        DispatchQueue.main.async {
            if toState == .paused, self.state == .running { self.state = .paused }
            if toState == .running, self.state == .paused { self.state = .running }
        }
    }

    func workoutSession(_ workoutSession: HKWorkoutSession, didFailWithError error: Error) {
        DispatchQueue.main.async { self.fail("The run stopped. \(error.localizedDescription)") }
    }

    // MARK: HKLiveWorkoutBuilderDelegate
    func workoutBuilderDidCollectEvent(_ workoutBuilder: HKLiveWorkoutBuilder) {}

    func workoutBuilder(_ workoutBuilder: HKLiveWorkoutBuilder, didCollectDataOf collectedTypes: Set<HKSampleType>) {
        var hr: Double?, m: Double?
        if let t = HKQuantityType.quantityType(forIdentifier: .heartRate), collectedTypes.contains(t) {
            hr = workoutBuilder.statistics(for: t)?.mostRecentQuantity()?.doubleValue(for: HKUnit.count().unitDivided(by: .minute()))
        }
        if let t = HKQuantityType.quantityType(forIdentifier: .distanceWalkingRunning), collectedTypes.contains(t) {
            m = workoutBuilder.statistics(for: t)?.sumQuantity()?.doubleValue(for: .meter())
        }
        DispatchQueue.main.async {
            if let hr = hr { self.heartRate = hr }
            if let m = m { self.meters = m }
        }
    }
}
