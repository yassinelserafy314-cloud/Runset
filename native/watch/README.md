# Runset on Apple Watch

Step 1 (this folder): the watch shows the sessions the iPhone app sends — today and the next two days — read only.
Steps 2 and 3 add ticking sets with a rest timer, and run/walk intervals with heart rate saved to Apple Health.

- `RunsetWatch/` — the watch app (target RunsetWatch, watchOS 10+, bundle fit.runset.app.watchkitapp), embedded in the iPhone app. The target was added with tools/add_watch_target.py because Xcode crashed in File > New > Target.
- `phone/RunsetWatchLink.swift` — goes into the iPhone app target (next to RunsetNativePlugin.swift).
- `phone/RunsetNativePlugin-watch-additions.swift.txt` — three plugin methods to merge into RunsetNativePlugin.swift.
- The web side is `watchSync()`, `watchDay()`, `applyWatchTick()` and `watchDrain()` in index.html; test: test/watch_test.py.

Sync: the phone sends the snapshot as the WatchConnectivity application context (latest wins). The watch will send
ticks with transferUserInfo (queued, delivered even if the phone app is closed); the phone keeps them until the web app
has applied them. A tick is the set's state, not a toggle, so applying it twice is harmless.
