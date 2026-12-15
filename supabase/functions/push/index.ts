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
async function nameOf(id: string) { const r = await sb.from('profiles').select('name').eq('id', id).maybeSingle(); return (r.data?.name || 'A friend') as string }

async function sendTo(userId: string, payload: Record<string, unknown>) {
  const subs = await sb.from('push_subscriptions').select('*').eq('user_id', userId)
  let sent = 0
  for (const s of subs.data || []) {
    try {
      await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, JSON.stringify(payload), { TTL: 3600, urgency: 'high' })
      sent++
    } catch (e: any) {
      if (e?.statusCode === 404 || e?.statusCode === 410) await sb.from('push_subscriptions').delete().eq('endpoint', s.endpoint)
      else console.error('push failed', e?.statusCode, e?.body)
    }
  }
  return sent
}

Deno.serve(async (req) => {
  const c = await config()
  if (req.headers.get('x-hook-secret') !== c.hook_secret) return new Response('forbidden', { status: 403 })
  const { table, op, record: r } = await req.json()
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
  } else if (table === 'coach') {
    to = r.to_user; p = { title: String(r.title).slice(0, 80), body: String(r.body).slice(0, 200), url: APP, tag: r.tag || 'coach' }
  }
  if (!to || !p) return Response.json({ skipped: true })
  return Response.json({ sent: await sendTo(to, p) })
})
