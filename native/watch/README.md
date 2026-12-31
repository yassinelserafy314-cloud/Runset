# Runset on Apple Watch

Step 1: the watch shows the sessions the iPhone app sends (today and the next two days). Step 2: tap a set, check the weight and reps, Done; the set goes back to the phone and a rest timer taps your wrist (a local notification covers a lowered wrist).
Step 3: Start run on a run day runs a running workout (HKWorkoutSession) with the plan's intervals, wrist taps at each change, heart rate and distance, and saves it to Apple Health on Finish; the iPhone app's Apple Health sync (applyRuns) logs it as the day's run. The watch target has the HealthKit entitlement and the workout background mode.

- `RunsetWatch/` — the watch app (target RunsetWatch, watchOS 10+, bundle fit.runset.app.watchkitapp), embedded in the iPhone app. The target was added with tools/add_watch_target.py because Xcode crashed in File > New > Target.
- `phone/RunsetWatchLink.swift` — goes into the iPhone app target (next to RunsetNativePlugin.swift).
- `phone/RunsetNativePlugin-watch-additions.swift.txt` — three plugin methods to merge into RunsetNativePlugin.swift.
- The web side is `watchSync()`, `watchDay()`, `applyWatchTick()` and `watchDrain()` in index.html; test: test/watch_test.py.

Sync: the phone sends the snapshot as the WatchConnectivity application context (latest wins). The watch will send
ticks with transferUserInfo (queued, delivered even if the phone app is closed); the phone keeps them until the web app
has applied them. A tick is the set's state, not a toggle, so applying it twice is harmless.
