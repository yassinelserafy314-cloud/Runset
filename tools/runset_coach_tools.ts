// Runset tools, part 2: readiness, recovery, training detail and the AI coach's journal, decisions, reviews and lessons.
// Registered by makeServer in tools.ts. SOURCE OF TRUTH: tools/runset_coach_tools.ts; tools/sync_tools.py copies it into each function as coach_tools.ts.
import type { SupabaseClient } from 'npm:@supabase/supabase-js@2'
import { z } from 'npm:zod@3.25.76'
import { DOW, NONSP, addD, diff, fail, isoDate, knowledge, load, materialize, ok, pauseOn, pd, planFor, readinessFrom, saveProgram, sportsOf } from './tools.ts'
import type { Json } from './tools.ts'

export function registerCoachTools(server: any, sb: SupabaseClient, uid: string) {
  server.registerTool('get_readiness', {
    title: 'Read readiness',
    description: 'How ready the body is to train on a date, as a score 1-5 worked out in code from watch data (recovery, HRV and resting HR against the user\'s own 7-day average, sleep, yesterday\'s strain), with the action to take. score is null when there is no watch data: then there is no readiness score and the check-in is information only. Also returns that day\'s check-in and the last 7 days of scores. Do not recompute or override the score.',
    inputSchema: { date: isoDate }, annotations: { readOnlyHint: true },
  }, async (a) => {
    const [h, l] = await Promise.all([
      sb.from('health_daily').select('day,recovery,hrv,rhr,strain,sleep_hours,calibrating').eq('user_id', uid).gte('day', addD(a.date, -15)).lte('day', a.date).order('day'),
      sb.from('logs').select('data').eq('user_id', uid).eq('day', a.date).maybeSingle()])
    if (h.error) throw new Error(h.error.message)
    const rows = h.data || [], today = readinessFrom(rows, a.date)
    const week = Array.from({ length: 7 }, (_, i) => addD(a.date, -i)).map(d => ({ date: d, score: (readinessFrom(rows, d) as Json).score }))
    return ok({ ...today, last_7_days: week, check_in: l.data?.data?.check || null })
  })

  server.registerTool('coach_knowledge', {
    title: 'Read the coaching knowledge file',
    description: 'Runset\'s coaching rules as lookup tables: readiness actions, gym progression, plan templates, running ladder, schedule problems (missed sessions, travel, illness), sports, pain and safety, answer shapes and what never to do. Read it before coaching and follow it.',
    inputSchema: {}, annotations: { readOnlyHint: true },
  }, async () => { const k = await knowledge(); return k ? ok(k) : fail('The knowledge file is not reachable right now.') })

  server.registerTool('get_recovery', {
    title: 'Read recovery, strain and sleep',
    description: 'Daily Whoop data synced into Runset: recovery % (green 67+, yellow 34-66, red under 34), HRV (ms), resting HR, sleep hours and performance, day strain, and Whoop workouts. Use it to adjust today\'s session intensity or spot trends. Empty if the user has not connected Whoop in Runset Settings.',
    inputSchema: { start: isoDate, end: isoDate },
    annotations: { readOnlyHint: true },
  }, async (a) => {
    const r = await sb.from('health_daily').select('day,recovery,hrv,rhr,spo2,skin_temp,strain,sleep_hours,sleep_perf,sleep_need_hours,resp_rate,workouts,calibrating').eq('user_id', uid).gte('day', a.start).lte('day', a.end).order('day')
    if (r.error) throw new Error(r.error.message)
    if (!r.data?.length) return ok('No Whoop data for those dates. The user can connect Whoop in Runset: Settings → Account → Whoop.')
    return ok(r.data)
  })

  // ---------- AI coach: detail, journal, decisions, reviews, lessons ----------
  server.registerTool('get_training_detail', {
    title: 'Read training detail',
    description: 'Day by day: every gym set (kg × reps), how each exercise felt (easy/good/hard), runs (km, minutes, effort), sports, the morning check-in, habits, and what was planned vs done. Use for coaching decisions; get_overview only has summaries.',
    inputSchema: { start: isoDate, end: isoDate }, annotations: { readOnlyHint: true },
  }, async (a) => {
    if (diff(a.start, a.end) > 62 || diff(a.start, a.end) < 0) return fail('Use a range of up to 62 days, start before end.')
    const { c, set } = await load(sb, uid)
    const r = await sb.from('logs').select('day,data').eq('user_id', uid).gte('day', a.start).lte('day', a.end).order('day'); if (r.error) throw new Error(r.error.message)
    const logs: Record<string, Json> = {}; (r.data || []).forEach((x: Json) => { logs[x.day] = x.data })
    const exName = (id: string) => { for (const s of Object.values(c.sessions || {}) as Json[]) for (const e of s.exercises || []) if (e.id === id) return e.name; return id }
    const out: Json[] = []
    for (let d = a.start; d <= a.end; d = addD(d, 1)) {
      const l = logs[d] || {}, row: Json = { date: d, day: DOW[pd(d).getUTCDay()], planned: planFor(c, set, d).map((p: Json) => p.name + (p.kind === 'gym' ? ' (gym)' : '')) }
      if ((c.overrides || {})[d]?.light) row.light_day = true
      if (pauseOn(set, d)) row.paused = pauseOn(set, d).type
      if (l.trip?.done) row.hotel_workout_done = true
      if (l.gym) row.gym = { session: c.sessions?.[l.gym.session]?.name || l.gym.session, finished: !!l.gym.done, exercises: Object.entries(l.gym.sets || {}).map(([id, arr]: [string, Json]) => ({ name: exName(id), sets: (arr || []).filter((x: Json) => x && x.done).map((x: Json) => [x.kg ? x.kg + 'kg' : '', x.reps ? x.reps + ' reps' : '', x.sec ? x.sec + 's' : ''].filter(Boolean).join(' × ')), feel: l.gym.feel?.[id] || null, ...(l.gym.wu?.[id]?.some((x: Json) => x && x.done) ? { warm_up_sets: l.gym.wu[id].filter((x: Json) => x && x.done).length } : {}), ...(l.gym.xs?.[id]?.some((x: Json) => x && x.done) ? { extra_sets: l.gym.xs[id].filter((x: Json) => x && x.done).map((x: Json) => [x.kg ? x.kg + 'kg' : '', x.reps ? x.reps + ' reps' : '', x.sec ? x.sec + 's' : ''].filter(Boolean).join(' × ')) } : {}) })).filter((e: Json) => e.sets.length), ...(l.gym.blk ? { blocks: l.gym.blk } : {}), ...(l.gym.edits ? { changed_during_workout: Object.entries(l.gym.edits).map(([id, d]: [string, Json]) => ({ exercise: exName(id), change: d.act === 'swap' ? 'swapped for ' + (d.to?.name || '?') : d.act === 'skip' ? 'skipped' : 'moved to the end', reason: ({ busy: 'machine or space taken', tired: 'too tired', pain: 'pain or discomfort', time: 'short on time', equip: 'missing equipment', other: 'other' } as Json)[d.why] || d.why })) } : {}) }
      if (l.run) row.run = { done: !!l.run.done, km: l.run.km ?? null, min: l.run.min ?? null, effort: l.run.rpe ?? null, source: l.run.src || null }
      const sp: Json[] = []; for (const k in l) if (!NONSP.includes(k) && l[k] && typeof l[k] === 'object') sp.push({ sport: sportsOf(c).find(x => x.id === k)?.name || k, done: !!l[k].done, min: l[k].min ?? null, rating: l[k].rating ?? null, notes: l[k].focus || l[k].notes || null })
      if (sp.length) row.sports = sp
      if (l.check && Object.keys(l.check).length) row.check_in = l.check
      if (l.habits) row.habits = l.habits
      if (Object.keys(row).length > 3 || row.planned.length) out.push(row)
    }
    return ok(out)
  })

  server.registerTool('coach_journal', {
    title: 'Read the coach journal',
    description: 'Your memory as this user\'s coach: active lessons you learned about them, your recent decisions with reasoning, expected effect, outcome reviews, the user\'s feedback (👍/👎, notes, undone), decisions now due for review, and recent automatic recovery adjustments. Read this before deciding anything.',
    inputSchema: { today: isoDate }, annotations: { readOnlyHint: true },
  }, async ({ today }) => {
    const [ls, ds, ra] = await Promise.all([
      sb.from('coach_lessons').select('id,lesson,created_at').eq('user_id', uid).eq('active', true).order('created_at'),
      sb.from('coach_decisions').select('id,created_at,title,summary,reasoning,evidence,expected,review_on,changed,outcome,outcome_score,reviewed_at,feedback,feedback_note,undone_at').eq('user_id', uid).gte('created_at', addD(today, -60)).order('created_at', { ascending: false }).limit(40),
      sb.from('recovery_actions').select('*').eq('user_id', uid).gte('day', addD(today, -14)).order('day')])
    if (ls.error) throw new Error(ls.error.message); if (ds.error) throw new Error(ds.error.message)
    const dec = ds.data || []
    return ok({
      lessons: ls.data || [],
      due_for_review: dec.filter((d: Json) => !d.reviewed_at && d.review_on && d.review_on <= today).map((d: Json) => ({ id: d.id, title: d.title, expected: d.expected, made: d.created_at.slice(0, 10), feedback: d.feedback, undone: !!d.undone_at })),
      decisions: dec,
      automatic_recovery_adjustments: ra.data || [],
      score_so_far: { reviewed: dec.filter((d: Json) => d.reviewed_at).length, worked: dec.filter((d: Json) => d.outcome_score === 1).length, didnt: dec.filter((d: Json) => d.outcome_score === -1).length, thumbs_up: dec.filter((d: Json) => d.feedback === 'up').length, thumbs_down: dec.filter((d: Json) => d.feedback === 'down').length, undone: dec.filter((d: Json) => d.undone_at).length },
    })
  })

  server.registerTool('coach_start', {
    title: 'Start a coaching change',
    description: 'Call right before you change the plan. It saves the current plan so record_decision can show the user exactly what changed and let them undo it.',
    inputSchema: {},
  }, async () => {
    const { c, set } = await load(sb, uid)
    const r = await sb.from('coach_state').upsert({ user_id: uid, snapshot: { program: c, dayOv: set.dayOv || {} }, snap_at: new Date().toISOString() }, { onConflict: 'user_id' }); if (r.error) throw new Error(r.error.message)
    return ok('Plan saved. Make your changes, then call record_decision.')
  })

  server.registerTool('record_decision', {
    title: 'Record a coaching decision',
    description: 'Log what you decided and why, after changing the plan (or after deciding to keep it). If the plan changed since coach_start, the user gets a notification and can undo it in the app. Write title and summary for the user in plain words; reasoning and evidence are for you to check later. Always set expected and review_on so you can grade the decision.',
    inputSchema: {
      title: z.string().min(3).max(120).describe('Short, for the notification, e.g. "Thursday gym moved to Friday"'),
      summary: z.string().max(600).describe('What changed and why, in 1–3 plain sentences for the user'),
      reasoning: z.string().max(2500).describe('Your full reasoning, including lessons applied'),
      evidence: z.record(z.any()).default({}).describe('The numbers you used, e.g. {"recovery": 31, "hrv_vs_avg": "-22%", "feel": "hard"}'),
      expected: z.string().max(600).describe('What should happen if this was right, measurable, e.g. "Recovery back above 50% by Saturday; hits 10 reps on goblet squat"'),
      review_on: isoDate.describe('When to judge it, usually 2–10 days later'),
    },
  }, async (a) => {
    const { c, set } = await load(sb, uid), now = { program: c, dayOv: set.dayOv || {} }
    const st = await sb.from('coach_state').select('snapshot,snap_at').eq('user_id', uid).maybeSingle()
    const fresh = st.data?.snap_at && Date.now() - new Date(st.data.snap_at).getTime() < 3 * 3600e3
    const before = fresh ? st.data!.snapshot : null
    const changed = !!before && JSON.stringify(before) !== JSON.stringify(now)
    const r = await sb.from('coach_decisions').insert({ user_id: uid, title: a.title, summary: a.summary, reasoning: a.reasoning, evidence: a.evidence, expected: a.expected, review_on: a.review_on, changed, before: changed ? before : null, after: changed ? now : null }).select('id').single()
    if (r.error) throw new Error(r.error.message)
    await sb.from('coach_state').upsert({ user_id: uid, snapshot: now, snap_at: new Date().toISOString() }, { onConflict: 'user_id' })
    return ok(changed ? `Recorded (${r.data.id}). The user was notified and can undo it in the app.` : `Recorded as a decision without plan changes (${r.data.id}).${before ? '' : ' Call coach_start before changing the plan next time so the user can undo.'}`)
  })

  server.registerTool('review_decision', {
    title: 'Grade a past decision',
    description: 'Judge a decision once its review date has passed: compare what happened with what you expected, using the data and the user\'s feedback. Add a lesson when it teaches you something about this user.',
    inputSchema: { id: z.string().uuid(), outcome: z.string().min(3).max(1200).describe('What actually happened vs expected'), score: z.union([z.literal(1), z.literal(0), z.literal(-1)]).describe('1 worked, 0 unclear, -1 did not work'), lesson: z.string().max(400).optional() },
  }, async (a) => {
    const r = await sb.from('coach_decisions').update({ outcome: a.outcome, outcome_score: a.score, reviewed_at: new Date().toISOString() }).eq('id', a.id).eq('user_id', uid).select('id'); if (r.error) throw new Error(r.error.message)
    if (!r.data?.length) return fail('No such decision.')
    if (a.lesson) { const l = await sb.from('coach_lessons').insert({ user_id: uid, lesson: a.lesson, from_decision: a.id }); if (l.error) throw new Error(l.error.message) }
    return ok('Reviewed.' + (a.lesson ? ' Lesson saved.' : ''))
  })

  server.registerTool('manage_lessons', {
    title: 'Add or retire coaching lessons',
    description: 'Keep the lesson list short and true. Retire lessons that later evidence contradicts or that a newer lesson replaces. At most 25 active lessons.',
    inputSchema: { add: z.array(z.string().min(3).max(400)).max(5).default([]), retire: z.array(z.string().uuid()).max(10).default([]) },
  }, async (a) => {
    if (a.retire.length) { const r = await sb.from('coach_lessons').update({ active: false }).eq('user_id', uid).in('id', a.retire); if (r.error) throw new Error(r.error.message) }
    if (a.add.length) {
      const n = await sb.from('coach_lessons').select('id', { count: 'exact', head: true }).eq('user_id', uid).eq('active', true)
      if ((n.count || 0) + a.add.length > 25) return fail('Too many active lessons. Retire some first.')
      const r = await sb.from('coach_lessons').insert(a.add.map(lesson => ({ user_id: uid, lesson }))); if (r.error) throw new Error(r.error.message)
    }
    return ok(`Added ${a.add.length}, retired ${a.retire.length}.`)
  })

  server.registerTool('set_day_intensity', {
    title: 'Make a day lighter',
    description: 'light: every gym exercise that day has one set fewer and one more rep in reserve (use for low recovery, poor sleep, soreness). normal: removes that. Today or later.',
    inputSchema: { date: isoDate, today: isoDate, level: z.enum(['light', 'normal']) },
  }, async (a) => {
    if (a.date < a.today) return fail('Only today or later.')
    const { c } = await load(sb, uid); if (!c.start) return fail('No program yet.')
    materialize(c); c.overrides = c.overrides || {}; const ov = { ...(c.overrides[a.date] || {}) }
    if (a.level === 'light') ov.light = true; else delete ov.light
    if (Object.keys(ov).length) c.overrides[a.date] = ov; else delete c.overrides[a.date]
    await saveProgram(sb, uid, c); return ok(`${a.date} set to ${a.level}.`)
  })
}
