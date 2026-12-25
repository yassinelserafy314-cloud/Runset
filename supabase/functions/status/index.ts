// Runset status: works out, for each day, how many planned sessions a person had and how many they finished.
// Feeds session streaks and team streaks. Called by database triggers (on logs, programs, settings) and a nightly job.
import { createClient } from 'npm:@supabase/supabase-js@2'

const admin = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } })
const TZ = 'Africa/Cairo'
const WINDOW = 21
type Json = any

const localToday = () => new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date())
const pd = (s: string) => { const [y, m, d] = s.split('-').map(Number); return new Date(Date.UTC(y, m - 1, d)) }
const addD = (s: string, n: number) => { const d = pd(s); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10) }
const NONSP = ['gym', 'run', 'desk', 'tasks', 'check', 'habits', 'water', 'date', 'times', 'trip']

function sportsOf(c: Json): Json[] {
  if (Array.isArray(c.sports)) return c.sports
  const d = c.tennisDays
  return d && d.length ? [{ id: 'tennis', name: 'Tennis', days: d }] : []
}
// Same rules as the app's plan(): one-off changes in settings.dayOv win, then program overrides, then the weekly pattern.
function planned(c: Json, set: Json, date: string): string[] {
  if (!c?.start || date < c.start) return []
  // Paused (sick or trip, settings.pauses): nothing planned, so it never counts as missed.
  if (((set && set.pauses) || []).some((p: Json) => p && p.from && p.from <= date && date <= (p.to || '9999-12-31'))) return []
  const d = pd(date).getUTCDay(), ov = (c.overrides || {})[date] || {}, uo = ((set && set.dayOv) || {})[date] || {}
  const out: string[] = []
  const run = 'run' in uo ? uo.run : 'run' in ov ? ov.run : (c.runDays || []).includes(d)
  if (run) out.push('run')
  sportsOf(c).forEach(x => { const on = x.id in uo ? uo[x.id] : x.id in ov ? ov[x.id] : (x.days || []).includes(d); if (on) out.push(x.id) })
  const gym = 'gym' in ov ? ov.gym : (c.gymDays || {})[d]
  if (gym && c.sessions?.[gym]) out.push('gym')
  return out
}
const doneKey = (l: Json, k: string) => k === 'gym' ? !!(l?.gym && l.gym.done) : !!(l?.[k] && l[k].done)
function doneKeys(l: Json) { const o: string[] = []; if (!l) return o; if (l.gym?.done) o.push('gym'); if (l.run?.done) o.push('run'); for (const k in l) if (!NONSP.includes(k) && l[k]?.done) o.push(k); return o }

async function computeUser(uid: string, secret: string | null, nudge: boolean) {
  const [p, s] = await Promise.all([admin.from('programs').select('data').eq('user_id', uid).maybeSingle(), admin.from('settings').select('data').eq('user_id', uid).maybeSingle()])
  const c = p.data?.data, set = s.data?.data || {}
  if (!c?.start) return { days: 0 }
  const today = localToday(), from = addD(today, -(WINDOW - 1))
  const lg = await admin.from('logs').select('day,data').eq('user_id', uid).gte('day', from).lte('day', today)
  const logs: Record<string, Json> = {}; (lg.data || []).forEach((r: Json) => { logs[r.day] = r.data })
  const prevToday = await admin.from('day_status').select('planned,done,nudged').eq('user_id', uid).eq('day', today).maybeSingle()
  const rows: Json[] = []
  for (let d = from; d <= today; d = addD(d, 1)) {
    if (d < c.start) continue // days before this block keep whatever was recorded at the time
    const pl = planned(c, set, d), l = logs[d], dk = doneKeys(l)
    const done = pl.filter(k => doneKey(l, k)).length, extra = dk.filter(k => !pl.includes(k)).length
    rows.push({ user_id: uid, day: d, planned: pl.length, done, extra, missed: pl.filter(k => !doneKey(l, k)), updated_at: new Date().toISOString() })
  }
  if (rows.length) { const r = await admin.from('day_status').upsert(rows, { onConflict: 'user_id,day' }); if (r.error) throw new Error(r.error.message) }
  await applyFreezes(uid, c.start, today, secret)
  // Just finished everything planned today? Tell teammates who still have sessions left.
  const t = rows.find(r => r.day === today)
  const wasComplete = prevToday.data && prevToday.data.planned > 0 && prevToday.data.done >= prevToday.data.planned
  // Teammates hear 'finished today' once a day at most, even if the day is unticked and ticked again.
  if (nudge && secret && t && t.planned > 0 && t.done >= t.planned && !wasComplete && !prevToday.data?.nudged) {
    await admin.from('day_status').update({ nudged: true }).eq('user_id', uid).eq('day', today)
    await nudgeTeammates(uid, today, secret)
  }
  return { days: rows.length }
}

// Streak freezes: finish every planned session in a block week (7 days from the block start) to earn one, hold at most 2.
// A past day with a missed session spends one automatically, so the session streak and group streaks survive it.
// Worked out from the full day history every time, so the result is always the same for the same history.
const MAX_FREEZES = 2
async function applyFreezes(uid: string, start: string, today: string, secret: string | null) {
  const all = await admin.from('day_status').select('day,planned,done,frozen').eq('user_id', uid).lt('day', today).order('day')
  if (all.error) throw new Error(all.error.message)
  const days = all.data || []
  const wk = (d: string) => Math.floor((pd(d).getTime() - pd(start).getTime()) / 864e5 / 7)
  let avail = 0, earned = 0, used = 0, curW: number | null = null, wPlanned = 0, wFull = true
  const changes: { day: string, frozen: boolean }[] = []
  const closeWeek = () => { if (curW !== null && wPlanned > 0 && wFull) { earned++; avail = Math.min(MAX_FREEZES, avail + 1) } }
  for (const r of days) {
    const w = wk(r.day)
    if (w !== curW) { closeWeek(); curW = w; wPlanned = 0; wFull = true }
    wPlanned += r.planned
    const miss = r.planned > r.done
    if (miss) wFull = false
    let fz = false
    if (miss && avail > 0) { avail--; used++; fz = true }
    if (fz !== !!r.frozen) changes.push({ day: r.day, frozen: fz })
  }
  // The current week only counts once it is over.
  if (curW !== null) { const lastDay = addD(start, curW * 7 + 6); if (lastDay < today) closeWeek() }
  for (const ch of changes) {
    const u = await admin.from('day_status').update({ frozen: ch.frozen }).eq('user_id', uid).eq('day', ch.day); if (u.error) throw new Error(u.error.message)
  }
  await admin.from('streak_bank').upsert({ user_id: uid, available: avail, earned, used, updated_at: new Date().toISOString() }, { onConflict: 'user_id' })
  const fresh = changes.filter(x => x.frozen && x.day >= addD(today, -2))
  if (secret && fresh.length) {
    const dn = new Intl.DateTimeFormat('en-GB', { weekday: 'long', timeZone: 'UTC' }).format(pd(fresh[fresh.length - 1].day))
    await fetch(Deno.env.get('SUPABASE_URL') + '/functions/v1/push', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-hook-secret': secret },
      body: JSON.stringify({ table: 'coach', op: 'INSERT', record: { to_user: uid, title: '🧊 Streak freeze used', body: `You missed a session on ${dn}, so a freeze kept your streaks alive. ${avail ? avail + ' left.' : 'Finish a full week to earn another.'}`, tag: 'freeze-' + fresh[fresh.length - 1].day } }) }).catch(() => {})
  }
}

async function nudgeTeammates(uid: string, today: string, secret: string) {
  const mine = await admin.from('team_members').select('team_id').eq('user_id', uid).eq('status', 'active')
  const ids = (mine.data || []).map((r: Json) => r.team_id); if (!ids.length) return
  const { data: teams } = await admin.from('teams').select('id,name,started_on').in('id', ids).eq('status', 'active').not('started_on', 'is', null)
  if (!teams?.length) return
  const me = await admin.from('profiles').select('name').eq('id', uid).maybeSingle(); const nm = me.data?.name || 'A teammate'
  for (const tm of teams) {
    const mem = await admin.from('team_members').select('user_id').eq('team_id', tm.id).eq('status', 'active').neq('user_id', uid)
    const sk = await admin.rpc('team_streak_of', { t: tm.id }); const n = sk.data?.[0]?.streak || 0
    const label = tm.name ? `the ${tm.name} streak` : 'your group streak'
    for (const m of mem.data || []) {
      const st = await admin.from('day_status').select('planned,done').eq('user_id', m.user_id).eq('day', today).maybeSingle()
      if (!st.data || st.data.planned === 0 || st.data.done >= st.data.planned) continue
      await fetch(Deno.env.get('SUPABASE_URL') + '/functions/v1/push', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-hook-secret': secret },
        body: JSON.stringify({ table: 'coach', op: 'INSERT', record: { to_user: m.user_id, title: `🔥 ${nm} finished today’s training`, body: n ? `Your turn: finish yours to keep ${label} at ${n} days.` : `Your turn: finish yours to get ${label} going.`, tag: 'team-' + tm.id + '-' + today } }) }).catch(() => {})
    }
  }
}

Deno.serve(async (req) => {
  const { data: c } = await admin.rpc('push_config'); const secret = c?.[0]?.hook_secret
  if (!secret || req.headers.get('x-hook-secret') !== secret) return new Response('forbidden', { status: 403 })
  const b = await req.json().catch(() => ({}))
  const ids: string[] = b.user_id ? [b.user_id] : ((await admin.from('programs').select('user_id')).data || []).map((r: Json) => r.user_id)
  const res: Json[] = []
  for (const id of ids) { try { res.push({ id, ...(await computeUser(id, secret, !!b.user_id)) }) } catch (e: any) { res.push({ id, error: String(e?.message || e) }) } }
  return Response.json({ n: res.length, res })
})
