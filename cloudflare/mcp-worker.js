// Cloudflare Worker for mcp.runset.fit: forwards the Runset connector to Supabase.
const TARGET = 'https://rqkwcvilkpokxackjhvo.supabase.co/functions/v1/mcp';
export default {
  async fetch(req) {
    const url = new URL(req.url);
    const headers = new Headers(req.headers);
    headers.set('x-runset-public-url', 'https://mcp.runset.fit');
    headers.delete('host');
    const init = { method: req.method, headers, redirect: 'manual' };
    if (req.method !== 'GET' && req.method !== 'HEAD') init.body = req.body;
    return fetch(TARGET + url.pathname.replace(/\/$/, '') + url.search, init);
  }
};
