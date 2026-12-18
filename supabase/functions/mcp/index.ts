// Runset connector: an MCP server that lets each person's Claude read and edit
// their own Runset training, within fixed limits. Every request runs as the
// signed-in user, so the database's row-level security applies.
import { WebStandardStreamableHTTPServerTransport } from 'npm:@modelcontextprotocol/sdk@1.25.3/server/webStandardStreamableHttp.js'
import { createClient } from 'npm:@supabase/supabase-js@2'
import { makeServer } from './tools.ts'

const SB_URL = Deno.env.get('SUPABASE_URL')!
const SB_KEY = Deno.env.get('SUPABASE_ANON_KEY')!
const PUBLIC_URL = Deno.env.get('RUNSET_PUBLIC_URL') || (SB_URL.replace(/\/$/, '') + '/functions/v1/mcp')
const AUTH_ISSUER = Deno.env.get('RUNSET_AUTH_ISSUER') || (SB_URL.replace(/\/$/, '') + '/auth/v1')

// ---------- HTTP: discovery, auth, MCP ----------
const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, content-type, mcp-protocol-version, mcp-session-id, accept', 'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS', 'Access-Control-Expose-Headers': 'WWW-Authenticate, Mcp-Session-Id' }
const PROXIES = ['https://mcp.runset.fit']
function publicURL(req: Request) { const p = req.headers.get('x-runset-public-url'); return p && PROXIES.includes(p) ? p : PUBLIC_URL }
function unauthorized(req: Request, msg: string) {
  const metaURL = publicURL(req) + '/.well-known/oauth-protected-resource'
  return new Response(JSON.stringify({ error: 'unauthorized', error_description: msg }), { status: 401, headers: { ...cors, 'Content-Type': 'application/json', 'WWW-Authenticate': `Bearer resource_metadata="${metaURL}"` } })
}

export async function handle(req: Request): Promise<Response> {
  const url = new URL(req.url)
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors })
  if (url.pathname.endsWith('/.well-known/oauth-protected-resource') || url.pathname.includes('/.well-known/oauth-protected-resource/')) {
    return Response.json({ resource: publicURL(req), authorization_servers: [AUTH_ISSUER], bearer_methods_supported: ['header'], resource_name: 'Runset' }, { headers: cors })
  }
  const m = (req.headers.get('authorization') || '').match(/^Bearer\s+(.+)$/i)
  if (!m) return unauthorized(req, 'Sign in to Runset to continue.')
  const token = m[1]
  const sb = createClient(SB_URL, SB_KEY, { global: { headers: { Authorization: `Bearer ${token}` } }, auth: { persistSession: false, autoRefreshToken: false } })
  const { data, error } = await sb.auth.getUser(token)
  if (error || !data?.user) return unauthorized(req, 'Your Runset sign-in has expired. Reconnect to continue.')
  if (req.method === 'GET') return new Response(JSON.stringify({ error: 'Use POST' }), { status: 405, headers: { ...cors, Allow: 'POST' } })
  const server = makeServer(sb, data.user.id)
  const transport = new WebStandardStreamableHTTPServerTransport({ sessionIdGenerator: undefined, enableJsonResponse: true })
  await server.connect(transport)
  const res = await transport.handleRequest(req)
  const h = new Headers(res.headers); Object.entries(cors).forEach(([k, v]) => h.set(k, v))
  return new Response(res.body, { status: res.status, headers: h })
}

Deno.serve(handle)
