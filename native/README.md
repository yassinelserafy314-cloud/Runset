# Runset iPhone and Android app

A small native shell (Capacitor) around https://runset.fit. The app itself stays the website, so every update
you push to GitHub reaches the phone app straight away. The native part adds Apple Health on iPhone and
Health Connect on Android through `@capgo/capacitor-health`; `src/health.js` in the website talks to it.

What it does once the person taps Settings → Connections → Apple Health → Connect:
- runs from the watch or any running app fill in planned runs (distance and time)
- tennis, padel, football and other sports fill in that day's planned sport (minutes)
- last night's sleep fills the morning check-in when Whoop hasn't already
Gym sessions are not auto-completed, because Runset needs the sets.
Writing Runset workouts into Apple Health is not supported by the plugin yet.

## Build it (on a Mac, once)
1. Install Xcode and Node.js. In this folder run `npm install`, then `npm run add:ios`.
2. `npm run ios` opens Xcode. In the Runset target:
   - Signing & Capabilities → + Capability → HealthKit.
   - Info → add `NSHealthShareUsageDescription`: "Runset reads your workouts and sleep so runs, sports and your morning check-in fill in by themselves."
   - Info → add `NSHealthUpdateUsageDescription`: "Runset may save your workouts to Apple Health."
3. Pick your iPhone and press Run. In the app: Settings → Connections → Apple Health → Connect.
4. Android: `npm run add:android`, `npm run android`, then follow the plugin's Health Connect steps.

## App Store notes
- Apple reviews apps that only load a website (guideline 4.2). Health sync, notifications and the watch
  data are real native features, which helps; if review still objects, switch `server.url` off and copy the
  site into `www/` at build time.
- HealthKit apps need a privacy policy (runset.fit/privacy) and must not use health data for advertising.
- Sign-in: add `runset://` or the app's domain to the Supabase redirect URLs if Google sign-in is used in the app.

## Run tracking (build 9+)
- Plugin: `@capacitor/geolocation` (in package.json; `npx cap sync ios` adds it to CapApp-SPM).
- Info.plist needs `NSLocationWhenInUseUsageDescription` and `NSLocationAlwaysAndWhenInUseUsageDescription` (same text: "Runset uses your location while you track a run, to draw your route and measure distance and pace."). The app only asks for While Using; no background location mode.
- Live Activity push updates: `NSSupportsLiveActivitiesFrequentUpdates` = YES in Info.plist.
