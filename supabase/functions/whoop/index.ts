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
  const out: any[] = []; let next = ''
  for (let i = 0; i < 20; i++) {
    const q = new URLSearchParams({ limit: '25', start }); if (next) q.set('nextToken', next)
    const r = await fetch(`${API}${path}?${q}`, { headers: { Authorization: 'Bearer ' + token } })
    if (r.status === 429) { await new Promise(s => setTimeout(s, 1500)); i--; continue }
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
      await admin.from('whoop_states').delete().eq('state', state)
      const t = await tokenRequest({ grant_type: 'authorization_code', code, redirect_uri: REDIRECT })
      let wid: number | null = null
      try { const p = await fetch(API + '/v2/user/profile/basic', { headers: { Authorization: 'Bearer ' + t.access_token } }); if (p.ok) wid = (await p.json()).user_id ?? null } catch (_) { /* optional */ }
      const r = await admin.from('whoop_links').upsert({ user_id: st.user_id, whoop_user_id: wid, access_token: t.access_token, refresh_token: t.refresh_token, expires_at: new Date(Date.now() + (t.expires_in || 3600) * 1000).toISOString(), connected_at: new Date().toISOString(), last_error: null }, { onConflict: 'user_id' })
      if (r.error) throw new Error(r.error.message)
      try { await syncUser(st.user_id, 14) } catch (_) { /* first sync can retry later */ }
      return back('connected')
    }
    if (path === '/sync' && req.method === 'POST') {
      const u = await userFrom(req); if (!u) return json({ error: 'Sign in first' }, 401)
      return json(await syncUser(u.id, 7))
    }
    if (path === '/disconnect' && req.method === 'POST') {
      const u = await userFrom(req); if (!u) return json({ error: 'Sign in first' }, 401)
      await admin.from('whoop_links').delete().eq('user_id', u.id); return json({ ok: true })
    }
    if (path === '/cron' && req.method === 'POST') {
      const { data: c } = await admin.rpc('push_config'); if (!c?.[0] || req.headers.get('x-hook-secret') !== c[0].hook_secret) return new Response('forbidden', { status: 403 })
      const { data: links } = await admin.from('whoop_links').select('user_id'); const res: any[] = []
      for (const l of links || []) { try { res.push({ ok: true, ...(await syncUser(l.user_id, 3)) }) } catch (e: any) { res.push({ ok: false, error: String(e?.message || e) }) } }
      return json({ synced: res.length, res })
    }
    return json({ error: 'not found' }, 404)
  } catch (e: any) {
    console.error(e)
    if (path === '/callback') return back('error')
    return json({ error: String(e?.message || e) }, 500)
  }
})
