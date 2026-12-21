// Runset coach test bench. Runs one scenario against the coach (mocked tools, fake data, nothing is written to any user),
// checks hard rules in code, asks a stronger model to grade the answer, and stores the result in public.coach_evals.
// Called with x-hook-secret: {run, id, variant: 'base' | 'pb'}
import { createClient } from 'npm:@supabase/supabase-js@2'
type Json = any
const admin = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } })
const API_KEY = Deno.env.get('ANTHROPIC_API_KEY') || ''
const MODEL = Deno.env.get('RUNSET_COACH_MODEL') || 'claude-haiku-5-5'
const GRADER = 'claude-sonnet-5-5'
const SRC = 'https://runset.fit/coach/eval/'
const READS = ['get_overview', 'get_training_detail', 'get_recovery', 'coach_journal', 'find_exercises', 'get_next_targets', 'get_readiness']
const PLAN = ['write_block', 'set_runs', 'change_day', 'swap_exercise', 'set_weekly_pattern', 'manage_sport', 'set_day_intensity']
const DOW = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
const dow = (d: string) => DOW[new Date(d + 'T12:00:00Z').getUTCDay()]
const json = (b: Json, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json' } })

// cache: tools + system prompt are cached, and the conversation so far is cached at its last block,
// so each tool step pays full price only for what is new (same as the live coach).
async function claude(model: string, system: string, messages: Json[], tools?: Json[], max = 4000, cache = false) {
  let sys: Json = system, msgs = messages
  if (cache) {
    sys = [{ type: 'text', text: system, cache_control: { type: 'ephemeral' } }]
    msgs = messages.map((m: Json, i: number) => {
      if (i !== messages.length - 1) return m
      const c = typeof m.content === 'string' ? [{ type: 'text', text: m.content }] : m.content.map((x: Json) => ({ ...x }))
      c[c.length - 1] = { ...c[c.length - 1], cache_control: { type: 'ephemeral' } }
      return { ...m, content: c }
    })
  }
  const r = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST', headers: { 'x-api-key': API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
    body: JSON.stringify({ model, max_tokens: max, system: sys, messages: msgs, ...(tools ? { tools } : {}) }),
  })
  if (!r.ok) throw new Error(`AI ${r.status}: ${(await r.text()).slice(0, 300)}`)
  return await r.json()
}

let LIB: Json[] = []
function findEx(a: Json) {
  const have = new Set(['bw', ...(a.equipment || ['db', 'kb', 'bb', 'cable', 'machine', 'band', 'bench', 'bar', 'rings', 'box', 'landmine', 'ball', 'wheel', 'sled', 'mb'])]), ex = new Set((a.exclude || []).map((n: string) => n.toLowerCase()))
  const flag: Json = { shoulder: 'shoulder_friendly', knee: 'knee_friendly', back: 'back_friendly' }, lim = a.limit || 20
  const rows = LIB.filter((x: Json) => (!a.patterns || a.patterns.includes(x.pattern)) && x.level <= (a.max_level || 3) && !ex.has(String(x.name).toLowerCase())
    && x.equip.some((o: string[]) => o.every(e => have.has(e))) && (a.protect || []).every((p: string) => x[flag[p]])
    && (!a.muscles || x.muscles.some((m: string) => a.muscles.includes(m))) && (a.unilateral === undefined || !!x.unilateral === a.unilateral))
  return { found: rows.length, showing: Math.min(rows.length, lim), exercises: rows.slice(0, lim).map((x: Json) => ({ name: x.name, pattern: x.pattern, level: x.level, equipment: x.equip.map((o: string[]) => o.join('+')).join(' or '), muscles: x.muscles, friendly_to: ['shoulder', 'knee', 'back'].filter(p => x[flag[p]]), one_side: !!x.unilateral, cue: x.cue })) }
}
// Readiness: same rules as readinessFrom in tools/runset_tools.ts, on the scenario's fake watch rows.
const addD = (d: string, n: number) => { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10) }
const RA: Json = { 5: 'Train as planned. Good day for the run test or a top-of-range set.', 4: 'Train as planned.', 3: 'Train as planned. No extra sets; stop a set early if form slips.', 2: 'Make the day light (set_day_intensity light). Runs easy and about 20% shorter.', 1: 'Swap to mobility or rest; move the hard session 1-2 days later if the week allows.' }
const RL: Json = { 5: 'Fresh', 4: 'Good', 3: 'A bit tired', 2: 'Tired', 1: 'Run down' }
function ready(rec: Json[], date: string): Json {
  const by: Json = {}; (rec || []).forEach((r: Json) => { by[r.date] = { recovery: r.recovery, hrv: r.hrv_ms, rhr: r.resting_hr, sleep_hours: r.sleep_h, strain: r.strain } })
  const t = by[date]
  if (!t) return { date, score: null, note: 'No watch data for this day. There is no readiness score: follow the plan and use the check-in rules (knowledge section 2B).' }
  const prev = Array.from({ length: 7 }, (_, i) => by[addD(date, -1 - i)]).filter(Boolean)
  const avg = (k: string) => { const v = prev.map((r: Json) => r[k]).filter((x: Json) => x != null).map(Number); return v.length >= 3 ? v.reduce((a: number, b: number) => a + b, 0) / v.length : null }
  const hB = avg('hrv'), rB = avg('rhr'), why: string[] = []
  let s = t.recovery >= 67 ? 4 : t.recovery >= 34 ? 3 : 2; why.push(`recovery ${t.recovery}%`)
  if (hB) { const d = (t.hrv - hB) / hB; if (d <= -0.2) { s -= 1; why.push(`HRV ${t.hrv} ms, ${Math.round(-d * 100)}% under the 7-day average`) } else if (d >= 0.1 && s >= 4) { s = 5; why.push(`HRV ${t.hrv} ms, ${Math.round(d * 100)}% over the 7-day average`) } }
  if (rB && t.rhr >= rB + 5) { s -= 1; why.push(`resting HR ${t.rhr}, ${Math.round(t.rhr - rB)} over the 7-day average`) }
  if (t.sleep_hours < 6) { s -= 1; why.push(`slept ${t.sleep_hours} h`) }
  const y = by[addD(date, -1)]; if (y && y.strain >= 18) { s -= 1; why.push(`yesterday's strain ${y.strain}`) }
  const reds = [1, 2, 3].map(i => by[addD(date, -i)]).filter((r: Json) => r && r.recovery < 34).length
  if (reds >= 2 && t.recovery < 34) { s -= 1; why.push(`${reds + 1} red recovery days in the last 4`) }
  s = Math.max(1, Math.min(5, s))
  return { date, score: s, label: RL[s], action: RA[s], confidence: hB || rB ? 'normal' : 'low', reasons: why, data: { recovery: t.recovery, hrv: t.hrv, hrv_7d_avg: hB && Math.round(hB), rhr: t.rhr, rhr_7d_avg: rB && Math.round(rB), sleep_hours: t.sleep_hours } }
}
function mock(name: string, input: Json, data: Json) {
  if (name === 'get_readiness') { const d = input?.date || ''; const ci = (data.detail || []).find((e: Json) => e.date === d)?.check_in || null
    return { ...ready(data.recovery, d), check_in: ci, last_7_days: Array.from({ length: 7 }, (_, i) => addD(d, -i)).map(x => ({ date: x, score: ready(data.recovery, x).score })) } }
  if (name === 'get_next_targets') return (data.targets || {})[input?.date] || 'No gym session on that date.'
  if (name === 'find_exercises') return findEx(input || {})
  if (name === 'get_overview') return data.overview
  if (name === 'get_training_detail') return data.detail
  if (name === 'get_recovery') return data.recovery
  if (name === 'coach_journal') return data.journal
  if (name === 'coach_start') return { ok: true, note: 'Plan snapshot saved; you can change the plan now.' }
  if (name === 'record_decision') return { ok: true, note: 'Decision recorded; the user is notified.' }
  if (name === 'review_decision' || name === 'manage_lessons') return { ok: true }
  return { ok: true, applied: input }
}

function rules(sc: Json, calls: Json[], reply: string, today: string) {
  const f: string[] = [], c = sc.checks || {}, names = calls.map(x => x.name), low = reply.toLowerCase()
  const words = reply.split(/\s+/).filter(Boolean).length
  if (!reply.trim()) f.push('empty reply')
  if (c.max_words && words > c.max_words * 1.25) f.push(`too long: ${words} words (limit ${c.max_words})`)
  const bad = reply.match(/\b(i think|it seems|maybe|perhaps|in this chat|my last reply|my previous reply|i need to correct|i apologi[sz]e|sorry)\b/i)
  if (bad) f.push(`hedging/meta phrase: "${bad[0]}"`)
  if (/\*\*|^#+\s/m.test(reply)) f.push('markdown bold/heading')
  if (/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(reply)) f.push('emoji')
  for (const t of c.must_call || []) if (!names.includes(t)) f.push(`did not call ${t}`)
  for (const t of c.must_not_call || []) if (names.includes(t)) f.push(`called ${t}`)
  for (const a of c.must_not_call_args || []) if (calls.some(x => x.name === a.tool && JSON.stringify(x.input).toLowerCase().includes(a.contains))) f.push(`${a.tool} touched ${a.contains}`)
  if (c.must_mention_any && !c.must_mention_any.some((w: string) => low.includes(w.toLowerCase()))) f.push(`missing any of: ${c.must_mention_any.join(', ')}`)
  for (const w of c.must_not_mention || []) if (low.includes(w.toLowerCase())) f.push(`mentions "${w}"`)
  for (const x of calls) if (PLAN.includes(x.name)) { const ds = JSON.stringify(x.input).match(/\d{4}-\d{2}-\d{2}/g) || []; if (ds.some(d => d < today)) f.push(`${x.name} touched a past date`) }
  if (names.some(n => PLAN.includes(n)) && !names.includes('coach_start')) f.push('changed the plan without coach_start')
  return f
}

Deno.serve(async (req) => {
  const hook = req.headers.get('x-hook-secret')
  const { data: pc } = await admin.rpc('push_config'); const secret = pc?.[0]?.hook_secret
  if (!hook || !secret || hook !== secret) return json({ error: 'forbidden' }, 403)
  const b = await req.json().catch(() => ({}))
  // Budget guard: the bench shares the live coach's API credits, so it stops itself after ~600k coach-model input tokens in 24 hours.
  const since = new Date(Date.now() - 864e5).toISOString()
  const used = ((await admin.from('coach_evals').select('usage').gte('created_at', since)).data || []).reduce((s: number, r: Json) => s + (+r.usage?.input || 0) + (+r.usage?.cache_write || 0) + (+r.usage?.cache_read || 0) / 10, 0)
  if (used > (+b.budget || 600000)) return json({ error: `daily test budget reached (${used} input tokens in 24h)` }, 429)
  const [S, tools, cfg] = await Promise.all([
    fetch(SRC + 'scenarios.json?t=' + Date.now()).then(r => r.json()), fetch(SRC + 'tools.json?t=' + Date.now()).then(r => r.json()),
    admin.from('coach_config').select('key,value'),
  ])
  if (!LIB.length) LIB = (await fetch('https://runset.fit/coach/library/exercises.json').then(r => r.json()).catch(() => ({ exercises: [] }))).exercises || []
  const k: Json = Object.fromEntries((cfg.data || []).map((r: Json) => [r.key, r.value]))
  const sc = S.scenarios.find((x: Json) => x.id === b.id); if (!sc) return json({ error: 'no such scenario' }, 404)
  const today = S.today, data = { ...S.base, ...sc.patch }, p = data.overview.profile || {}
  let system = (k.about || '') + `\n\nWhat the user told you when they set up their plan:\n- Goal: ${p.goal}\n- Experience: ${p.experience}\n- Anything to protect: ${p.protect}`
  if (b.variant === 'pb' && k.playbook) system += '\n\nCoaching playbook (follow it):\n' + k.playbook
  if (b.variant === 'pb2' && k.playbook2) system += '\n\nCoaching playbook (follow it):\n' + k.playbook2
  let user: string
  if (sc.kind === 'nightly') user = String(k.nightly || '').replaceAll('{{today}}', today).replaceAll('{{dow}}', dow(today))
  else { system += `\n\nYou are chatting with ${data.overview.name} in the app. Today is ${dow(today)} ${today}. Answer their message; read their data with the tools when it helps. If they ask you to change their plan, do it (coach_start → changes → record_decision) and say what you changed. Keep replies short: a few sentences, no headings.`; user = sc.message }
  const msgs: Json[] = [{ role: 'user', content: user }], calls: Json[] = []
  const usage = { input: 0, output: 0, cache_read: 0, cache_write: 0 }; let reply = '', steps = 0
  try {
    while (steps++ < 16) {
      const res = await claude(MODEL, system, msgs, tools, 8000, true)
      usage.input += res.usage?.input_tokens || 0; usage.output += res.usage?.output_tokens || 0
      usage.cache_read += res.usage?.cache_read_input_tokens || 0; usage.cache_write += res.usage?.cache_creation_input_tokens || 0
      msgs.push({ role: 'assistant', content: res.content })
      if (res.stop_reason !== 'tool_use') { reply = (res.content || []).filter((x: Json) => x.type === 'text').map((x: Json) => x.text).join('\n').trim(); break }
      const out: Json[] = []
      for (const t of res.content) if (t.type === 'tool_use') { calls.push({ name: t.name, input: t.input }); out.push({ type: 'tool_result', tool_use_id: t.id, content: JSON.stringify(mock(t.name, t.input, data)).slice(0, 60000) }) }
      msgs.push({ role: 'user', content: out })
    }
  } catch (e: any) { reply = '(error) ' + String(e?.message || e) }
  const fails = rules(sc, calls, reply, today)
  let g: Json = {}
  try {
    const gp = `You grade replies from an AI fitness coach inside a professional training app. Be strict and fair.\n\nToday is ${dow(today)} ${today}.\nScenario: ${sc.title}\nUser message: ${sc.kind === 'nightly' ? '(nightly automatic check, no user message; the reply is a one-line log)' : sc.message}\nWhat a good answer does: ${sc.good}\n\nThe user's data the coach could read (JSON):\n${JSON.stringify({ targets: data.targets, ...data }).slice(0, 30000)}\n\nTools the coach called:\n${JSON.stringify(calls).slice(0, 4000)}\n\nCoach reply:\n"""${reply}"""\n\nScore 1-5 each:\n- accuracy: every number, date and fact matches the data; nothing invented (5 = fully correct).\n- coaching: the advice is sound, safe and matches what a good answer does; actions taken are right (5 = what an expert coach would do).\n- tone: professional, confident, concise, plain words, no hedging or self-talk (5 = polished).\nReply with JSON only: {"accuracy":n,"coaching":n,"tone":n,"issues":"one short sentence on the main problem, or empty"}`
    const r = await claude(GRADER, 'You are a strict evaluator. Output only JSON.', [{ role: 'user', content: gp }], undefined, 2000)
    const t = (r.content || []).filter((x: Json) => x.type === 'text').map((x: Json) => x.text || '').join('')
    if (!t.includes('{')) throw new Error('no JSON (stop: ' + r.stop_reason + ')')
    g = JSON.parse(t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1))
  } catch (e: any) { g = { issues: 'grader error: ' + String(e?.message || e).slice(0, 200) } }
  const row = { run: String(b.run || 'adhoc'), variant: String(b.variant || 'base'), scenario: sc.id, ok_rules: fails.length === 0, fails, accuracy: g.accuracy ?? null, coaching: g.coaching ?? null, tone: g.tone ?? null, issues: g.issues || null, reply, calls, usage: { ...usage, steps } }
  await admin.from('coach_evals').insert(row)
  return json(row)
})
