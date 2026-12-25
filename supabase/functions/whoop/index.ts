// Runset ↔ Whoop: connect (OAuth), sync recovery, strain, sleep and workouts into health_daily.
import { createClient, SupabaseClient } from 'npm:@supabase/supabase-js@2'

const SB_URL = Deno.env.get('SUPABASE_URL')!
const admin = createClient(SB_URL, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } })
const CLIENT_ID = Deno.env.get('WHOOP_CLIENT_ID') || ''
const CLIENT_SECRET = Deno.env.get('WHOOP_CLIENT_SECRET') || ''
const REDIRECT = SB_URL.replace(/\/$/, '') + '/functions/v1/whoop/callback'
const APP = 'https://runset.fit/'
const API = 'https://api.prod.whoop.com/developer'
const AUTH = 'https://api.prod.whoop.com/oauth/oauth2/auth'
const TOKEN = 'https://api.prod.whoop.com/oauth/oauth2/token'
const SCOPES = 'offline read:recovery read:cycles read:sleep read:workout read:profile'
const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, content-type, apikey, x-client-info', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS' }
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { ...cors, 'Content-Type': 'application/json' } })
const back = (q: string) => Response.redirect(APP + '?whoop=' + q + '#settings', 302)

async function userFrom(req: Request) {
  const m = (req.headers.get('authorization') || '').match(/^Bearer\s+(.+)$/i); if (!m) return null
  const { data } = await admin.auth.getUser(m[1]); return data?.user || null
}
function randToken(n = 32) { const a = 'abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'; const b = crypto.getRandomValues(new Uint8Array(n)); return [...b].map(x => a[x % a.length]).join('') }
function randState() { const a = 'abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'; const b = crypto.getRandomValues(new Uint8Array(8)); return [...b].map(x => a[x % a.length]).join('') }

async function tokenRequest(params: Record<string, string>) {
  const r = await fetch(TOKEN, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ ...params, client_id: CLIENT_ID, client_secret: CLIENT_SECRET }) })
  const t = await r.json().catch(() => ({})); if (!r.ok) throw new Error('Whoop token error ' + r.status + ' ' + (t.error_description || t.error || '')); return t
}
async function accessFor(uid: string) {
  const { data: l } = await admin.from('whoop_links').select('*').eq('user_id', uid).maybeSingle(); if (!l) throw new Error('not connected')
  if (new Date(l.expires_at).getTime() - Date.now() > 120000) return l.access_token as string
  const t = await tokenRequest({ grant_type: 'refresh_token', refresh_token: l.refresh_token, scope: 'offline' })
  await admin.from('whoop_links').update({ access_token: t.access_token, refresh_token: t.refresh_token || l.refresh_token, expires_at: new Date(Date.now() + (t.expires_in || 3600) * 1000).toISOString() }).eq('user_id', uid)
  return t.access_token as string
}
async function getAll(token: string, path: string, start: string) {
  const out: any[] = []; let next = ''; let tries = 0
  for (let i = 0; i < 20; i++) {
    const q = new URLSearchParams({ limit: '25', start }); if (next) q.set('nextToken', next)
    const r = await fetch(`${API}${path}?${q}`, { headers: { Authorization: 'Bearer ' + token } })
    if (r.status === 429) { if (++tries > 3) throw new Error('Whoop is busy, try again later'); await new Promise(s => setTimeout(s, 1500 * tries)); i--; continue }
    if (!r.ok) throw new Error(`Whoop ${path} ${r.status}`)
    const j = await r.json(); out.push(...(j.records || [])); next = j.next_token || ''; if (!next) break
  }
  return out
}
function localDate(iso: string, offset?: string) {
  const t = new Date(iso).getTime(); const m = (offset || '+00:00').match(/^([+-])(\d\d):(\d\d)$/)
  const off = m ? (m[1] === '-' ? -1 : 1) * (+m[2] * 60 + +m[3]) : 0
  return new Date(t + off * 60000).toISOString().slice(0, 10)
}
const r1 = (n: unknown, d = 1) => n == null ? null : Math.round(+n * 10 ** d) / 10 ** d

async function syncUser(uid: string, days = 7) {
  try {
    const token = await accessFor(uid)
    const start = new Date(Date.now() - days * 864e5).toISOString()
    const [sleeps, recs, cycles, works] = await Promise.all([getAll(token, '/v2/activity/sleep', start), getAll(token, '/v2/recovery', start), getAll(token, '/v2/cycle', start), getAll(token, '/v2/activity/workout', start)])
    const rows: Record<string, any> = {}
    const row = (d: string) => rows[d] ||= { user_id: uid, day: d, source: 'whoop', workouts: [], updated_at: new Date().toISOString() }
    const sleepById = new Map<string, any>(); sleeps.forEach(s => sleepById.set(s.id, s))
    const cycleDay = new Map<string, string>()
    for (const rc of recs) {
      const s = sleepById.get(rc.sleep_id); if (!s || s.nap) continue
      const d = localDate(s.end, s.timezone_offset); const x = row(d); cycleDay.set(String(rc.cycle_id), d)
      const sc = rc.score || {}
      Object.assign(x, { recovery: sc.recovery_score != null ? Math.round(sc.recovery_score) : null, hrv: r1(sc.hrv_rmssd_milli), rhr: r1(sc.resting_heart_rate, 0), spo2: r1(sc.spo2_percentage), skin_temp: r1(sc.skin_temp_celsius), calibrating: !!sc.user_calibrating })
      const ss = s.score || {}, st = ss.stage_summary || {}, need = ss.sleep_needed || {}
      const asleep = (st.total_light_sleep_time_milli || 0) + (st.total_slow_wave_sleep_time_milli || 0) + (st.total_rem_sleep_time_milli || 0)
      Object.assign(x, { sleep_hours: asleep ? r1(asleep / 36e5, 2) : null, sleep_perf: ss.sleep_performance_percentage != null ? Math.round(ss.sleep_performance_percentage) : null, resp_rate: r1(ss.respiratory_rate),
        sleep_need_hours: need.baseline_milli ? r1(((need.baseline_milli || 0) + (need.need_from_sleep_debt_milli || 0) + (need.need_from_recent_strain_milli || 0) - (need.need_from_recent_nap_milli || 0)) / 36e5, 2) : null })
    }
    for (const c of cycles) {
      const d = cycleDay.get(String(c.id)) || localDate(c.start, c.timezone_offset)
      if (c.score && c.score.strain != null) row(d).strain = r1(c.score.strain)
    }
    for (const w of works) {
      const d = localDate(w.start, w.timezone_offset); const sc = w.score || {}
      row(d).workouts.push({ sport: w.sport_name || 'activity', strain: r1(sc.strain), min: Math.round((new Date(w.end).getTime() - new Date(w.start).getTime()) / 6e4), avg_hr: sc.average_heart_rate || null, km: sc.distance_meter ? r1(sc.distance_meter / 1000, 2) : null })
    }
    const list = Object.values(rows)
    if (list.length) { const r = await admin.from('health_daily').upsert(list, { onConflict: 'user_id,day,source' }); if (r.error) throw new Error(r.error.message) }
    await admin.from('whoop_links').update({ last_sync: new Date().toISOString(), last_error: null }).eq('user_id', uid)
    return { days: list.length }
  } catch (e: any) {
    await admin.from('whoop_links').update({ last_error: String(e?.message || e).slice(0, 300) }).eq('user_id', uid)
    throw e
  }
}

// ---------- auto-log runs Whoop recorded (no phone app needed) ----------
// Marks the run done with minutes and heart rate; distance is filled in later from Apple Health.
async function autoLogRuns(uid: string) {
  // Off unless the user turns it on (settings.whoopRuns): runs come from Apple Health so one source measures them.
  const st = await admin.from('settings').select('data').eq('user_id', uid).maybeSingle(); if (!st.data?.data?.whoopRuns) return []
  const since = new Date(Date.now() - 2 * 864e5).toISOString().slice(0, 10)
  const { data: hd } = await admin.from('health_daily').select('day,workouts').eq('user_id', uid).gte('day', since)
  const out: string[] = []
  for (const r of hd || []) {
    const runs = (r.workouts || []).filter((w: any) => /run/i.test(String(w.sport)) && (w.min || 0) >= 8)
    if (!runs.length) continue
    const w = runs.sort((a: any, b: any) => (b.min || 0) - (a.min || 0))[0]
    const lg = await admin.from('logs').select('data').eq('user_id', uid).eq('day', r.day).maybeSingle()
    const d: any = lg.data?.data || { date: r.day }
    if (d.run?.done) continue
    d.run = { ...(d.run || {}), done: true, ts: Date.now(), min: w.min, ...(w.km ? { km: w.km } : {}), ...(w.avg_hr ? { hr: w.avg_hr } : {}), src: 'whoop' }
    const up = await admin.from('logs').upsert({ user_id: uid, day: r.day, data: d }, { onConflict: 'user_id,day' }); if (up.error) throw new Error(up.error.message)
    out.push(r.day)
  }
  return out
}

// ---------- morning recovery check (rules only, no AI) ----------
// Acts once per day, on the first sync after Whoop scores that night's sleep.
// green/yellow: nothing. red: today's gym is lighter (one set fewer, +1 rep in reserve).
// red two days running, or HRV down 20%+ vs the week before with recovery under 50%: gym becomes an easy walk + mobility.
// Never touches tennis or other sports, never acts while Whoop is still calibrating, never changes a session already started.
async function recoveryCheck(uid: string, secret: string) {
  const { data: hd } = await admin.from('health_daily').select('day,recovery,hrv,calibrating').eq('user_id', uid).order('day', { ascending: false }).limit(11)
  const t = hd?.[0]; if (!t || t.recovery == null) return null
  const done = await admin.from('recovery_actions').select('day').eq('user_id', uid).eq('day', t.day).maybeSingle()
  if (done.data) return null
  const rec = (level: string, action: string) => admin.from('recovery_actions').insert({ user_id: uid, day: t.day, recovery: t.recovery, level, action })
  if (t.calibrating) { await rec('calibrating', 'none'); return 'calibrating' }
  const y = hd!.find(r => r.day === new Date(new Date(t.day + 'T12:00Z').getTime() - 864e5).toISOString().slice(0, 10))
  const hrvs = hd!.filter(r => r.hrv != null)
  const recent = hrvs.slice(0, 3), base = hrvs.slice(3, 10)
  const avg = (a: any[]) => a.reduce((x, r) => x + +r.hrv, 0) / a.length
  const hrvDrop = recent.length === 3 && base.length >= 5 && avg(recent) < 0.8 * avg(base)
  let level = t.recovery >= 34 ? 'ok' : 'red'
  if ((level === 'red' && y && y.recovery != null && y.recovery < 34) || (hrvDrop && t.recovery < 50)) level = 'rest'
  if (level === 'ok') { await rec('ok', 'none'); return 'ok' }
  const { data: prog } = await admin.from('programs').select('data').eq('user_id', uid).maybeSingle()
  const c = prog?.data; if (!c?.start) { await rec(level, 'no program'); return level }
  const dow = new Date(t.day + 'T12:00Z').getUTCDay(), ov = { ...((c.overrides || {})[t.day] || {}) }
  const gym = 'gym' in ov ? ov.gym : (c.gymDays || {})[dow]
  const lg = await admin.from('logs').select('data').eq('user_id', uid).eq('day', t.day).maybeSingle()
  const started = !!(lg.data?.data?.gym && (lg.data.data.gym.done || Object.keys(lg.data.data.gym.sets || {}).length))
  if (!gym || !c.sessions?.[gym] || started) { await rec(level, gym ? 'session already started' : 'no gym today'); return level }
  const name = c.sessions[gym].name || 'gym'
  let title = '', body = ''
  if (level === 'red') {
    ov.light = true
    title = `Recovery ${t.recovery}% (red)`
    body = `${name} is lighter today: one set fewer and one extra rep in reserve.`
  } else {
    ov.gym = null; ov.light = true
    ov.tasks = [...(ov.tasks || []).filter((x: any) => x.id !== 'recovery-day'), { id: 'recovery-day', short: 'Recovery', title: 'Easy walk + mobility', time: 'Morning', text: `Whoop says your body needs a lighter day (recovery ${t.recovery}%${hrvDrop ? ', HRV well below your usual' : ', red two days running'}). Walk 20–30 min at an easy pace, then do the warm-up mobility. ${name} is skipped today, not moved.` }]
    title = `Recovery ${t.recovery}%: take it easy`
    body = `${name} is swapped for an easy walk and mobility today. Runs stay, keep them gentle.`
  }
  c.overrides = { ...(c.overrides || {}), [t.day]: ov }
  const up = await admin.from('programs').update({ data: c }).eq('user_id', uid); if (up.error) throw new Error(up.error.message)
  await rec(level, level === 'red' ? 'lighter' : 'walk')
  try { await fetch(Deno.env.get('SUPABASE_URL') + '/functions/v1/push', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-hook-secret': secret }, body: JSON.stringify({ table: 'coach', op: 'INSERT', record: { to_user: uid, title, body, tag: 'recovery-' + t.day } }) }) } catch (_) { /* the plan change still stands */ }
  return level
}

Deno.serve(async (req) => {
  const url = new URL(req.url); const path = url.pathname.replace(/^.*\/whoop/, '') || '/'
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors })
  try {
    if (path === '/start' && req.method === 'POST') {
      if (!CLIENT_ID || !CLIENT_SECRET) return json({ error: 'Whoop isn’t set up on the server yet.' }, 503)
      const u = await userFrom(req); if (!u) return json({ error: 'Sign in first' }, 401)
      await admin.from('whoop_states').delete().lt('created_at', new Date(Date.now() - 36e5).toISOString())
      const state = randState(); await admin.from('whoop_states').insert({ state, user_id: u.id })
      const q = new URLSearchParams({ response_type: 'code', client_id: CLIENT_ID, redirect_uri: REDIRECT, scope: SCOPES, state })
      return json({ url: `${AUTH}?${q}` })
    }
    if (path === '/callback' && req.method === 'GET') {
      const code = url.searchParams.get('code'), state = url.searchParams.get('state') || ''
      if (url.searchParams.get('error') || !code) return back('cancelled')
      const { data: st } = await admin.from('whoop_states').select('*').eq('state', state).maybeSingle()
      if (!st || Date.now() - new Date(st.created_at).getTime() > 15 * 6e4) return back('expired')
      const t = await tokenRequest({ grant_type: 'authorization_code', code, redirect_uri: REDIRECT })
      let wid: number | null = null
      try { const p = await fetch(API + '/v2/user/profile/basic', { headers: { Authorization: 'Bearer ' + t.access_token } }); if (p.ok) wid = (await p.json()).user_id ?? null } catch (_) { /* optional */ }
      // The tokens wait here until the Runset account that started the connection confirms it in the app (/confirm).
      // This stops someone from sending their own connect link to another person and getting that person's Whoop data.
      const confirm = randToken(32)
      const u2 = await admin.from('whoop_states').update({ confirm, tokens: { access_token: t.access_token, refresh_token: t.refresh_token, expires_in: t.expires_in || 3600 }, whoop_user_id: wid }).eq('state', state)
      if (u2.error) throw new Error(u2.error.message)
      return Response.redirect(APP + '?whoop=confirm&c=' + confirm + '#settings', 302)
    }
    if (path === '/confirm' && req.method === 'POST') {
      const u = await userFrom(req); if (!u) return json({ ok: false, reason: 'error' }, 401)
      const b = await req.json().catch(() => ({})); const c = String(b.c || '')
      if (!/^[A-Za-z0-9]{16,64}$/.test(c)) return json({ ok: false, reason: 'error' }, 400)
      const { data: st } = await admin.from('whoop_states').select('*').eq('confirm', c).maybeSingle()
      if (!st || !st.tokens || Date.now() - new Date(st.created_at).getTime() > 20 * 6e4) { if (st) await admin.from('whoop_states').delete().eq('state', st.state); return json({ ok: false, reason: 'expired' }) }
      await admin.from('whoop_states').delete().eq('state', st.state)
      if (st.user_id !== u.id) return json({ ok: false, reason: 'mismatch' })
      const t = st.tokens
      const r = await admin.from('whoop_links').upsert({ user_id: u.id, whoop_user_id: st.whoop_user_id, access_token: t.access_token, refresh_token: t.refresh_token, expires_at: new Date(Date.now() + (t.expires_in || 3600) * 1000).toISOString(), connected_at: new Date().toISOString(), last_error: null }, { onConflict: 'user_id' })
      if (r.error) throw new Error(r.error.message)
      try { await syncUser(u.id, 14) } catch (_) { /* first sync can retry later */ }
      return json({ ok: true })
    }
    if (path === '/sync' && req.method === 'POST') {
      const u = await userFrom(req); if (!u) return json({ error: 'Sign in first' }, 401)
      const { data: lk } = await admin.from('whoop_links').select('last_sync').eq('user_id', u.id).maybeSingle()
      if (lk?.last_sync && Date.now() - new Date(lk.last_sync).getTime() < 3 * 6e4) return json({ ok: true, skipped: 'synced a moment ago' })
      const r = await syncUser(u.id, 7); try { await autoLogRuns(u.id) } catch (_) { /* best effort */ }
      return json(r)
    }
    if (path === '/disconnect' && req.method === 'POST') {
      const u = await userFrom(req); if (!u) return json({ error: 'Sign in first' }, 401)
      await admin.from('whoop_links').delete().eq('user_id', u.id); return json({ ok: true })
    }
    if (path === '/cron' && req.method === 'POST') {
      const { data: c } = await admin.rpc('push_config'); if (!c?.[0]?.hook_secret || req.headers.get('x-hook-secret') !== c[0].hook_secret) return new Response('forbidden', { status: 403 })
      const { data: links } = await admin.from('whoop_links').select('user_id'); const res: any[] = []
      for (const l of links || []) { try { const r = await syncUser(l.user_id, 3); let check: any = null, runs: any = null; try { runs = await autoLogRuns(l.user_id) } catch (e: any) { runs = 'error: ' + String(e?.message || e) } try { check = await recoveryCheck(l.user_id, c[0].hook_secret) } catch (e: any) { check = 'error: ' + String(e?.message || e) } res.push({ ok: true, ...r, runs, check }) } catch (e: any) { res.push({ ok: false, error: String(e?.message || e) }) } }
      return json({ synced: res.length, res })
    }
    return json({ error: 'not found' }, 404)
  } catch (e: any) {
    console.error(e)
    if (path === '/callback') return back('error')
    return json({ error: String(e?.message || e) }, 500)
  }
})
