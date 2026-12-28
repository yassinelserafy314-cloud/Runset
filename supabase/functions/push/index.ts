// Runset push: sends phone notifications for messages, cheers, nudges,
// workout requests and new friends. Called by database triggers only.
import webpush from 'npm:web-push@3.6.7'
import { createClient } from 'npm:@supabase/supabase-js@2'

const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } })
const APP = 'https://runset.fit/'
let cfg: { vapid_public: string, vapid_private: string, hook_secret: string } | null = null

async function config() {
  if (cfg) return cfg
  const r = await sb.rpc('push_config'); if (r.error || !r.data?.[0]) throw new Error('push config missing')
  cfg = r.data[0]; webpush.setVapidDetails('mailto:yassinelserafy314@gmail.com', cfg!.vapid_public, cfg!.vapid_private); return cfg!
}
// ---------- Apple push (iPhone app). Tokens are stored in push_subscriptions as endpoint 'apns:<token>',
// auth = 'production' or 'sandbox' (apps run from Xcode use sandbox; TestFlight and the App Store use production).
const APNS_KEY = Deno.env.get('APNS_KEY_P8') || '', APNS_KEY_ID = Deno.env.get('APNS_KEY_ID') || '', APNS_TEAM = Deno.env.get('APNS_TEAM_ID') || ''
const APNS_TOPIC = Deno.env.get('APNS_BUNDLE_ID') || 'fit.runset.app'
const b64u = (b: ArrayBuffer | Uint8Array | string) => { const u = typeof b === 'string' ? new TextEncoder().encode(b) : new Uint8Array(b as ArrayBuffer); let s = ''; u.forEach(x => s += String.fromCharCode(x)); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '') }
let apnsJwt: { t: string, at: number } | null = null, apnsKey: CryptoKey | null = null
async function apnsToken() {
  if (apnsJwt && Date.now() - apnsJwt.at < 40 * 60e3) return apnsJwt.t
  if (!apnsKey) { const pem = APNS_KEY.replace(/-----[^-]+-----/g, '').replace(/\s+/g, ''); const der = Uint8Array.from(atob(pem), c => c.charCodeAt(0))
    apnsKey = await crypto.subtle.importKey('pkcs8', der, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']) }
  const head = b64u(JSON.stringify({ alg: 'ES256', kid: APNS_KEY_ID })), body = b64u(JSON.stringify({ iss: APNS_TEAM, iat: Math.floor(Date.now() / 1000) }))
  const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, apnsKey, new TextEncoder().encode(head + '.' + body))
  apnsJwt = { t: head + '.' + body + '.' + b64u(sig), at: Date.now() }; return apnsJwt.t
}
async function apnsSend(token: string, env: string, p: Record<string, unknown>): Promise<number> {
  const host = env === 'sandbox' ? 'api.sandbox.push.apple.com' : 'api.push.apple.com'
  const r = await fetch(`https://${host}/3/device/${token}`, { method: 'POST', headers: { authorization: 'bearer ' + await apnsToken(), 'apns-topic': APNS_TOPIC, 'apns-push-type': 'alert', 'apns-priority': '10', 'apns-expiration': String(Math.floor(Date.now() / 1000) + 3600), ...(p.tag ? { 'apns-collapse-id': String(p.tag).slice(0, 64) } : {}) },
    body: JSON.stringify({ aps: { alert: { title: p.title, body: p.body }, sound: 'default', 'thread-id': String(p.tag || 'runset') }, url: p.url }) })
  if (r.status !== 200) { const t = await r.text(); console.error('apns', env, r.status, t.slice(0, 200)); if (r.status === 400 && /BadDeviceToken/.test(t)) return -1; if (r.status === 410 || /Unregistered/.test(t)) return -2 }
  return r.status === 200 ? 1 : 0
}
async function sendApns(s: any, p: Record<string, unknown>) {
  if (!APNS_KEY || !APNS_KEY_ID || !APNS_TEAM) return 0
  const token = s.endpoint.slice(5), env = s.auth === 'sandbox' ? 'sandbox' : 'production'
  let r = await apnsSend(token, env, p)
  if (r === -1) { const other = env === 'sandbox' ? 'production' : 'sandbox'; r = await apnsSend(token, other, p); if (r === 1) await sb.from('push_subscriptions').update({ auth: other }).eq('endpoint', s.endpoint) }
  if (r === -1 || r === -2) { await sb.from('push_subscriptions').delete().eq('endpoint', s.endpoint); return 0 }
  return r
}
// ---------- Live Activity interval timer. The database's cron job calls this (table 'live') when an interval change is due;
// live_due() hands over the due rows and deletes them, so each is sent once. Tokens are Live Activity push tokens.
// TestFlight and the App Store use production; an app run from Xcode uses sandbox, so a BadDeviceToken is retried there.
async function liveSend(token: string, env: string, state: Record<string, unknown>, final: boolean): Promise<number> {
  const host = env === 'sandbox' ? 'api.sandbox.push.apple.com' : 'api.push.apple.com'
  const now = Math.floor(Date.now() / 1000), ends = Number(state.endsAt) + 978307200 // seconds since 2001 → since 1970
  const aps: Record<string, unknown> = final
    ? { timestamp: now, event: 'end', 'content-state': state, 'dismissal-date': Math.floor(ends) + 60 }
    : { timestamp: now, event: 'update', 'content-state': state, 'stale-date': Math.floor(ends) + 120 }
  const r = await fetch(`https://${host}/3/device/${token}`, { method: 'POST', headers: { authorization: 'bearer ' + await apnsToken(), 'apns-topic': APNS_TOPIC + '.push-type.liveactivity', 'apns-push-type': 'liveactivity', 'apns-priority': '10', 'apns-expiration': String(now + 60) },
    body: JSON.stringify({ aps }) })
  if (r.status === 200) return 1
  const t = await r.text(); console.error('live apns', env, r.status, t.slice(0, 200))
  return r.status === 400 && /BadDeviceToken/.test(t) ? -1 : 0
}
async function liveTick() {
  if (!APNS_KEY || !APNS_KEY_ID || !APNS_TEAM) return 0
  const due = await sb.rpc('live_due'); if (due.error) { console.error('live_due', due.error.message); return 0 }
  let sent = 0
  for (const d of due.data || []) {
    try {
      let r = await liveSend(d.token, 'production', d.state, d.final)
      if (r === -1) r = await liveSend(d.token, 'sandbox', d.state, d.final)
      if (r === 1) sent++
    } catch (e: any) { console.error('live failed', String(e?.message || e)) }
  }
  return sent
}

async function nameOf(id: string) { const r = await sb.from('profiles').select('name').eq('id', id).maybeSingle(); return (r.data?.name || 'A friend') as string }

const WEB_PUSH_OK = /^https:\/\/(web\.push\.apple\.com|fcm\.googleapis\.com|updates\.push\.services\.mozilla\.com|push\.services\.mozilla\.com|[a-z0-9-]+\.notify\.windows\.com)\//
async function sendTo(userId: string, payload: Record<string, unknown>) {
  const subs = await sb.from('push_subscriptions').select('*').eq('user_id', userId)
  let sent = 0
  for (const s of subs.data || []) {
    if (String(s.endpoint).startsWith('apns:')) { try { sent += await sendApns(s, payload) } catch (e: any) { console.error('apns failed', String(e?.message || e)) } continue }
    try {
      if (!WEB_PUSH_OK.test(s.endpoint)) continue // only real push services
      await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, JSON.stringify(payload), { TTL: 3600, urgency: 'high' })
      sent++
    } catch (e: any) {
      if (e?.statusCode === 404 || e?.statusCode === 410) await sb.from('push_subscriptions').delete().eq('endpoint', s.endpoint)
      else console.error('push failed', e?.statusCode, e?.body)
    }
  }
  return sent
}

const ADMIN_ID = 'b95be02b-45a4-4dce-a1b5-edc0c98e88b2' // Yassin, who reviews reports

Deno.serve(async (req) => {
  const c = await config()
  if (!c.hook_secret || req.headers.get('x-hook-secret') !== c.hook_secret) return new Response('forbidden', { status: 403 })
  const { table, op, record: r } = await req.json()
  if (table === 'live') return Response.json({ live: await liveTick() })
  let to = '', p: Record<string, unknown> | null = null
  if (table === 'messages') {
    to = r.to_user; const n = await nameOf(r.from_user)
    p = { title: n, body: String(r.body).slice(0, 180), url: APP + '#chat-' + r.from_user, tag: 'chat-' + r.from_user }
  } else if (table === 'cheers') {
    to = r.to_user; const n = await nameOf(r.from_user)
    p = r.kind === 'nudge'
      ? { title: '👋 ' + n + ' nudged you', body: 'Time to train? Tap to reply.', url: APP + '#chat-' + r.from_user, tag: 'nudge-' + r.from_user }
      : { title: '👏 ' + n + ' cheered you on', body: 'Keep it going!', url: APP + '#friends', tag: 'cheer-' + r.from_user }
  } else if (table === 'workout_requests') {
    if (op === 'INSERT') { to = r.to_user; const n = await nameOf(r.from_user); p = { title: '📋 ' + n + ' wants your workout', body: 'Share a copy of ' + r.session_name + '?', url: APP + '#friends', tag: 'req-' + r.id } }
    else if (r.status === 'accepted') { to = r.from_user; const n = await nameOf(r.to_user); p = { title: '📋 ' + n + ' shared ' + r.session_name, body: 'Tap to add it to your program.', url: APP + '#friends', tag: 'req-' + r.id } }
  } else if (table === 'friendships') {
    const [a, b] = [r.user_a, r.user_b]; const [na, nb] = await Promise.all([nameOf(a), nameOf(b)])
    await sendTo(a, { title: '🐶 You and ' + nb + ' are now friends', body: 'Say hi in Runset.', url: APP + '#chat-' + b, tag: 'friend-' + b })
    to = b; p = { title: '🐶 You and ' + na + ' are now friends', body: 'Say hi in Runset.', url: APP + '#chat-' + a, tag: 'friend-' + a }
  } else if (table === 'reports') {
    // Reports go to the developer so they can act within 24 hours. No reported text in the notification itself.
    to = ADMIN_ID; p = { title: '🚩 New report in Runset', body: String(r.reason || '').startsWith('Blocked') ? 'Someone blocked a user. Check the reports table.' : 'Someone reported a user. Review it within 24 hours.', url: APP, tag: 'report-' + r.id }
  } else if (table === 'coach') {
    to = r.to_user; p = { title: String(r.title).slice(0, 80), body: String(r.body).slice(0, 200), url: APP, tag: r.tag || 'coach' }
  }
  if (!to || !p) return Response.json({ skipped: true })
  return Response.json({ sent: await sendTo(to, p) })
})
