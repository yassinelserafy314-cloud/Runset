// Runset account deletion: the signed-in user deletes their own account and everything in it.
// Every table that holds a user's data is linked to auth.users with ON DELETE CASCADE, so deleting the
// auth user removes plan, logs, friends, chats, coach history, health data, Whoop links and push tokens.
// Body scan photos live in storage, which does not cascade, so they are removed first.
import { createClient } from 'npm:@supabase/supabase-js@2'

const SB_URL = Deno.env.get('SUPABASE_URL')!
const admin = createClient(SB_URL, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } })
const anon = createClient(SB_URL, Deno.env.get('SUPABASE_ANON_KEY')!, { auth: { persistSession: false } })
const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, content-type, apikey, x-client-info', 'Access-Control-Allow-Methods': 'POST, OPTIONS' }
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { ...cors, 'Content-Type': 'application/json' } })

async function removeFolder(bucket: string, prefix: string, depth = 0) {
  // Removes every file under prefix, including files inside sub-folders.
  for (let round = 0; round < 50; round++) {
    const { data, error } = await admin.storage.from(bucket).list(prefix, { limit: 100 })
    if (error) throw new Error('storage list: ' + error.message)
    if (!data || !data.length) return
    const files = data.filter((f) => f.id).map((f) => `${prefix}/${f.name}`)
    const dirs = data.filter((f) => !f.id).map((f) => `${prefix}/${f.name}`)
    if (depth < 5) for (const d of dirs) await removeFolder(bucket, d, depth + 1)
    if (files.length) { const r = await admin.storage.from(bucket).remove(files); if (r.error) throw new Error('storage remove: ' + r.error.message) }
    if (!files.length || data.length < 100) return
  }
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors })
  if (req.method !== 'POST') return json({ error: 'Use POST' }, 405)
  const m = (req.headers.get('authorization') || '').match(/^Bearer\s+(.+)$/i)
  if (!m) return json({ error: 'Sign in first.' }, 401)
  const { data, error } = await anon.auth.getUser(m[1])
  if (error || !data?.user) return json({ error: 'Your sign-in has expired. Sign in again, then delete.' }, 401)
  const uid = data.user.id
  const b = await req.json().catch(() => ({}))
  if (b.confirm !== 'DELETE') return json({ error: 'Type DELETE to confirm.' }, 400)
  try {
    await removeFolder('scans', uid)
    const d = await admin.auth.admin.deleteUser(uid)
    if (d.error) throw new Error(d.error.message)
    console.log('account deleted', uid)
    return json({ ok: true })
  } catch (e: any) {
    console.error(e)
    return json({ error: 'Couldn’t delete your account. Try again, or email yassinelserafy314@gmail.com.' }, 500)
  }
})
