// Runset ↔ Apple Health (iPhone app) and Health Connect (Android app).
// Only does anything inside the native app built with Capacitor and @capgo/capacitor-health.
// On the website every call resolves to "not available", so the web app keeps working as before.
(function () {
  const plug = () => (window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform() && window.Capacitor.Plugins && window.Capacitor.Plugins.Health) || null;
  const READ = ['workouts', 'sleep', 'heartRateVariability', 'restingHeartRate', 'heartRate', 'distance', 'steps'];
  const iso = d => new Date(d + 'T00:00:00').toISOString();
  const isoEnd = d => new Date(d + 'T23:59:59').toISOString();
  // Workout types from HealthKit / Health Connect, turned into Runset kinds.
  // kind: run | gym | sport (name is matched against the user's own sports) | other
  function kindOf(t) {
    const s = String(t || '').toLowerCase();
    if (/run|jog/.test(s)) return { kind: 'run' };
    if (/strength|weight|functional|crosstrain|cross_train|hiit|core/.test(s)) return { kind: 'gym' };
    const m = s.match(/tennis|padel|squash|badminton|pickleball|soccer|football|basketball|volleyball|swim|cycl|bik|yoga|pilates|boxing|martial|climb|row|golf|hik|walk|dance|cricket|rugby|hockey|table/);
    return m ? { kind: 'sport', name: m[0] } : { kind: 'other' };
  }
  const H = {
    async available() { const p = plug(); if (!p) return false; try { const r = await p.isAvailable(); return !!(r && r.available) } catch (e) { return false } },
    async connect() { const p = plug(); if (!p) return false; try { await p.requestAuthorization({ read: READ, write: [] }); return true } catch (e) { return false } },
    // [{ uuid, activityType, kind, sport, startDate, durationSec, distanceMeters, kcal, source }]
    async workouts(from, to) {
      const p = plug(); if (!p) return null;
      const r = await p.queryWorkouts({ startDate: iso(from), endDate: isoEnd(to), limit: 200, ascending: true });
      return ((r && r.workouts) || []).map(w => { const k = kindOf(w.workoutType); return {
        uuid: w.platformId || w.sourceId + ':' + w.startDate, activityType: k.kind === 'run' ? 'running' : String(w.workoutType || ''), kind: k.kind, sport: k.name || null,
        startDate: w.startDate, durationSec: +w.duration || 0, distanceMeters: +w.totalDistance || 0, kcal: +w.totalEnergyBurned || 0, source: w.sourceName || '' } });
    },
    // Hours asleep for the night that ends on `date` (sleep samples from 18:00 the day before to 12:00 on the day).
    async sleepHours(date) {
      const p = plug(); if (!p) return null;
      const d0 = new Date(date + 'T12:00:00'); const start = new Date(d0.getTime() - 18 * 3600e3).toISOString();
      const r = await p.readSamples({ dataType: 'sleep', startDate: start, endDate: d0.toISOString(), limit: 500, ascending: true });
      let ms = 0; ((r && r.samples) || []).forEach(s => { const st = String(s.sleepState || s.value || '').toLowerCase(); if (/awake|inbed|in_bed/.test(st)) return; ms += Date.parse(s.endDate) - Date.parse(s.startDate) });
      return ms > 0 ? Math.round(ms / 36e5 * 10) / 10 : null;
    },
    async latest(dataType, days) {
      const p = plug(); if (!p) return null;
      const end = new Date(), start = new Date(end.getTime() - (days || 2) * 864e5);
      const r = await p.readSamples({ dataType, startDate: start.toISOString(), endDate: end.toISOString(), limit: 1, ascending: false });
      const s = r && r.samples && r.samples[0]; return s ? +s.value : null;
    },
    kindOf,
  };
  window.RSHealth = H;
})();
