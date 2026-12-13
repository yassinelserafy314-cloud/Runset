"""Tiny fake Supabase (auth/user + PostgREST subset) for testing the MCP function."""
import json, re, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

UID = 'b95be02b-45a4-4dce-a1b5-edc0c98e88b2'
DB = {'programs': {UID: json.load(open(sys.argv[1]))}, 'settings': {UID: {"name": "Yassin", "dayOv": {}}}, 'logs': {}}
LOG = []

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def authed(self): return self.headers.get('Authorization') == 'Bearer good-token'
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path == '/auth/v1/user':
            return self.send(200, {"id": UID, "email": "y@x.com", "aud": "authenticated", "role": "authenticated"}) if self.authed() else self.send(401, {"msg": "bad jwt"})
        m = re.match(r'/rest/v1/(\w+)', u.path); t = m.group(1)
        single = 'vnd.pgrst.object' in (self.headers.get('Accept') or '')
        if t in ('programs', 'settings'):
            d = DB[t].get(UID)
            return self.send(200, {"data": d, "version": 1} if single else [{"data": d}])
        if t == 'logs':
            rows = [{"day": k, "data": v} for k, v in sorted(DB['logs'].items())]
            if 'day' in q:
                for cond in q['day']:
                    op, val = cond.split('.', 1)
                    rows = [r for r in rows if (op == 'eq' and r['day'] == val) or (op == 'gte' and r['day'] >= val) or (op == 'lte' and r['day'] <= val)]
            if single: return self.send(200, rows[0] if rows else None) if rows else self.send(200, None)
            return self.send(200, rows)
        self.send(200, [])
    def do_POST(self):
        u = urlparse(self.path); n = int(self.headers.get('Content-Length') or 0); body = json.loads(self.rfile.read(n) or b'null')
        if u.path.startswith('/rest/v1/rpc/friend_board'): return self.send(200, [{"is_me": True, "name": "Yassin", "level": 2, "streak": 1, "week_done": 2, "week_planned": 5, "week_start": "2026-12-07"}])
        t = re.match(r'/rest/v1/(\w+)', u.path).group(1)
        LOG.append((t, body))
        if t == 'logs': DB['logs'][body['day']] = body['data']
        else: DB[t][UID] = body['data']
        json.dump(DB, open('/tmp/mockdb.json', 'w'))
        self.send(201, [body])

HTTPServer(('127.0.0.1', 9999), H).serve_forever()
