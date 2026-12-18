// Runset run sync: pulls runs from Apple Health (through athletedata) into the user's Runset log.
// No AI is used. Called by a nightly/morning cron with x-hook-secret: {user_id, action?}
//   action 'tools' -> list athletedata tools (debug), 'raw' -> raw workouts result (debug), default -> sync
import { Client } from 'npm:@modelcontextprotocol/sdk@1.25.3/client/index.js'
import { StreamableHTTPClientTransport } from 'npm:@modelcontextprotocol/sdk@1.25.3/client/streamableHttp.js'
import { createClient } from 'npm:@supabase/supabase-js@2'

const admin = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } })
const KEY = Deno.env.get('ATHLETEDATA_KEY') || ''
const TZ = 'Africa/Cairo'
type Json = any
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json' } })
const day = (off = 0) => new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(Date.now() + off * 864e5))

async function connect() {
  const t = new StreamableHTTPClientTransport(new URL('https://mcp.athletedata.health/mcp'), { requestInit: { headers: { Authorization: `Bearer ${KEY}` } } })
  const c = new Client({ name: 'runset-sync', version: '1' }, { capabilities: {} })
  await c.connect(t); return c
}

Deno.serve(async (req) => {
  if (req.method !== 'POST') return json({ error: 'Use POST' }, 405)
  if (!KEY) return json({ error: 'ATHLETEDATA_KEY is not set' }, 503)
  const hook = req.headers.get('x-hook-secret')
  const { data: pc } = await admin.rpc('push_config')
  if (!hook || hook !== pc?.[0]?.hook_secret) return json({ error: 'forbidden' }, 403)
  const b = await req.json().catch(() => ({}))
  try {
    const c = await connect()
    if (b.action === 'tools') {
      const l = await c.listTools()
      return json(l.tools.filter((t: Json) => t.name === 'apple_health_get_workouts').map((t: Json) => ({ name: t.name, schema: t.inputSchema })))
    }
    const args = { ...(b.args || { start_date: day(-2), end_date: day(0) }) }
    const r: Json = await c.callTool({ name: 'apple_health_get_workouts', arguments: args })
    const text = (r.content || []).map((x: Json) => x.text || '').join('\n')
    if (b.action === 'raw') return json({ args, isError: r.isError, text: text.slice(0, 6000) })
    const uid = String(b.user_id || ''); if (!uid) return json({ error: 'user_id required' }, 400)
    let ws: Json[] = []
    try { ws = JSON.parse(text).workouts || [] } catch { return json({ error: 'Could not read athletedata reply', sample: text.slice(0, 200) }, 502) }
    // longest Running workout per local day (startDate carries the local offset)
    const best: Record<string, Json> = {}
    for (const w of ws) {
      if (w.activityType !== 'Running' || !w.distanceMeters || !w.durationSec) continue
      const d = String(w.startDate).slice(0, 10)
      if (!best[d] || w.durationSec > best[d].durationSec) best[d] = w
    }
    const done: Json[] = []
    for (const [d, w] of Object.entries(best)) {
      const km = Math.round(w.distanceMeters / 10) / 100, min = Math.max(1, Math.round(w.durationSec / 60))
      if (km < 0.2 || km > 100) continue
      const cur = await admin.from('logs').select('data').eq('user_id', uid).eq('day', d).maybeSingle()
      if (cur.error) throw new Error(cur.error.message)
      const l: Json = (cur.data && cur.data.data) || { date: d }
      if (l.run && l.run.done && l.run.km != null) continue // already has a distance
      l.run = { ...(l.run || {}), done: true, ts: l.run?.ts || Date.now(), km, min, src: 'applehealth' }
      const up = await admin.from('logs').upsert({ user_id: uid, day: d, data: l }, { onConflict: 'user_id,day' })
      if (up.error) throw new Error(up.error.message)
      done.push({ day: d, km, min })
    }
    return json({ synced: done, looked_at: Object.keys(best) })
  } catch (e: any) { return json({ error: String(e?.message || e).slice(0, 400) }, 500) }
})
