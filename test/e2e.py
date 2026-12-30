"""End-to-end test of the web app against a fake Supabase.
Run from the repo root with a static server on :8765."""
import json, base64, time, re, sys
from playwright.sync_api import sync_playwright

SB = 'https://rqkwcvilkpokxackjhvo.supabase.co'
ME = 'b95be02b-45a4-4dce-a1b5-edc0c98e88b2'
FRIEND = '22222222-2222-2222-2222-222222222222'
H = open('test/harness.js').read()
writes = []
state = {'programs': None, 'settings': {"name": "Yassin", "terms": {"v": 1},  "pet": {"breed": "golden", "coat": "golden", "name": "Zaatar", "equip": {"neck": "bandana"}, "seen": ["collar", "bandana"]}, "dayOv": {"2026-12-14": {"run": True, "tennis": False}}},
         'logs': {'2026-12-13': {"run": {"done": True, "km": 2.5, "min": 25}}}}

def b64(o): return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
tok = b64({"alg": "HS256"}) + '.' + b64({"sub": ME, "exp": int(time.time()) + 3600, "role": "authenticated"}) + '.x'
user = {"id": ME, "email": "yassin@example.com", "aud": "authenticated", "role": "authenticated", "app_metadata": {}, "user_metadata": {}, "created_at": "2026-12-13T00:00:00Z"}
session = {"access_token": tok, "token_type": "bearer", "expires_in": 3600, "expires_at": int(time.time()) + 3600, "refresh_token": "r", "user": user}
board = [
    {"user_id": ME, "name": "Yassin", "pet": {"breed": "golden", "coat": "golden", "name": "Zaatar"}, "level": 1, "xp": 180, "streak": 0, "week_start": None, "week_done": 0, "week_planned": 0, "by_type": {}, "ach": [], "prs": [], "last_session": None, "sessions": [], "is_me": True},
    {"user_id": FRIEND, "name": "Omar", "pet": {"breed": "husky", "coat": "grey", "name": "Storm", "equip": {"neck": "collar"}}, "level": 4, "xp": 2600, "streak": 2, "week_start": "2026-12-07", "week_done": 3, "week_planned": 4, "by_type": {}, "ach": [], "prs": None, "last_session": None, "sessions": [{"key": "A", "name": "Push day"}], "is_me": False}]

def handle(route):
    req = route.request; u = req.url; m = req.method
    if m == 'OPTIONS': return route.fulfill(status=204, body='')
    if '/auth/v1/token' in u: return route.fulfill(json=session)
    if '/auth/v1/' in u: return route.fulfill(json=user)
    if '/rest/v1/rpc/save_log' in u:
        import json as _j; b=_j.loads(req.post_data); cur=state['logs'].get(b['d'],{}); new={**cur,**b['data']}
        for k in ('check','habits'):
            if k in cur or k in b['data']: new[k]={**cur.get(k,{}),**b['data'].get(k,{})}
        state['logs'][b['d']]=new; writes.append(('POST','logs')); return route.fulfill(json=new)
    if '/rest/v1/rpc/friend_board' in u: return route.fulfill(json=board)
    if '/rest/v1/rpc/' in u: writes.append(('rpc', u.split('/rpc/')[1], req.post_data)); return route.fulfill(json=None)
    mt = re.search(r'/rest/v1/(\w+)', u)
    if not mt: return route.fulfill(status=404, body='')
    t = mt.group(1)
    single = 'vnd.pgrst.object' in (req.headers.get('accept') or '')
    if m == 'GET':
        if t == 'logs': return route.fulfill(json=[{"day": k, "data": v} for k, v in state['logs'].items()])
        if t in ('programs', 'settings'):
            d = state[t]; return route.fulfill(json=({"data": d} if d is not None else None) if single else ([{"data": d}] if d is not None else []))
        if t == 'profiles': return route.fulfill(json={"share": {"prs": False, "details": False}} if single else [{"share": {"prs": False, "details": False}}])
        if t == 'invites': return route.fulfill(json=[{"code": "a1b2c3d4e5f6"}])
        if t == 'cheers': return route.fulfill(json=[{"id": 1, "from_user": FRIEND, "to_user": ME, "day": time.strftime('%Y-%m-%d'), "emoji": "👏", "seen": False}])
        if t == 'workout_requests':
            if 'to_user=eq.' + ME in u: return route.fulfill(json=[{"id": 7, "from_user": FRIEND, "to_user": ME, "session_key": "A", "session_name": "Gym A · Full body", "status": "pending"}])
            return route.fulfill(json=[])
        return route.fulfill(json=[])
    body = req.post_data
    try: body = json.loads(body)
    except Exception: pass
    writes.append((m, t, body))
    if t == 'programs' and isinstance(body, dict): state['programs'] = body['data']
    return route.fulfill(status=201, json=[body] if not single else body)

def run():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        pg = ctx.new_page();pg.add_init_script("try{localStorage.setItem('rs_seen','1');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}")
        errs = []; pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
        pg.route(SB + '/**', handle)
        pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
        pg.goto('http://localhost:8765/test/blank.html')
        state['programs'] = pg.evaluate(H + ';window.__FX.program')
        # sign in
        pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(600)
        pg.fill('input[name=email]', 'yassin@example.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(1500)
        out = {}
        prog0 = state['programs'] or {}
        tdays = set((prog0.get('tennisDays') or []) + [d for sp in (prog0.get('sports') or []) if sp.get('id') == 'tennis' for d in sp.get('days', [])])
        import datetime as _dt
        _w = (_dt.date.today().weekday() + 1) % 7  # 0 = Sunday, like the app
        # tennis shows on Today exactly when today is a tennis day
        out['today_tennis_matches_plan'] = (pg.query_selector('[data-k="tennis"]') is not None) == (_w in tdays)
        pg.screenshot(path='test/s_today.png', full_page=True)
        # next tennis day (any weekday): tennis card shows
        pg.evaluate("location.hash='today'"); pg.wait_for_timeout(300)
        ahead = next((i for i in range(1, 8) if (_w + i) % 7 in tdays), None)
        for _ in range(ahead or 0): pg.click('[data-a=day][data-v="1"]'); pg.wait_for_timeout(150)
        out['next_tennis_day_card'] = ahead is not None and pg.query_selector('[data-k="tennis"]') is not None
        pg.screenshot(path='test/s_wed.png', full_page=True)
        # builder
        pg.goto('http://localhost:8765/index.html#build'); pg.wait_for_timeout(1500)
        pg.screenshot(path='test/s_build.png', full_page=True)
        pg.click('[data-bx=step][data-v=sports]'); pg.wait_for_timeout(200)
        pg.click('[data-bx=addsport]'); pg.wait_for_timeout(200)
        n = pg.evaluate("document.querySelectorAll('.bsport').length")
        pg.fill(f'.bsport:nth-of-type({n}) input[data-bp$=".name"]' if False else f'input[data-bp="sports.{n-1}.name"]', 'Padel')
        pg.fill(f'input[data-bp="sports.{n-1}.emoji"]', '🏓')
        pg.click('h1'); pg.wait_for_timeout(300)
        pg.click(f'[data-bx=sday][data-s^="s-"][data-d="5"]'); pg.wait_for_timeout(200)
        pg.click('[data-bx=step][data-v=week]'); pg.wait_for_timeout(200)
        pg.click('[data-bx=rday][data-d="2"]'); pg.wait_for_timeout(200)
        pg.click('[data-bx=step][data-v=gym]'); pg.wait_for_timeout(200)
        pg.click('[data-bx=opensess][data-k=A]'); pg.wait_for_timeout(200)
        pg.fill('input[data-bp="sessions.A.exercises.0.sets"]', '40'); pg.click('h1'); pg.wait_for_timeout(300)
        out['sets_clamped'] = pg.input_value('input[data-bp="sessions.A.exercises.0.sets"]')
        pg.click('[data-bx=pick][data-k=A]'); pg.wait_for_timeout(200)
        pg.fill('#bdq', 'lateral'); pg.wait_for_timeout(300)
        pg.click('[data-bx=addex]'); pg.wait_for_timeout(200)
        pg.click('[data-bx=step][data-v=runs]'); pg.wait_for_timeout(200)
        pg.click('[data-bx=runwk][data-i="1"]'); pg.wait_for_timeout(200)
        pg.click('[data-bx=rmode][data-i="1"][data-v=steady]'); pg.wait_for_timeout(200)
        pg.screenshot(path='test/s_build2.png', full_page=True)
        pg.click('[data-bx=savebd]'); pg.wait_for_timeout(800)
        prog = state['programs']
        out['saved_sports'] = [(x['name'], x.get('days')) for x in prog.get('sports', [])]
        out['saved_rundays'] = prog.get('runDays')
        out['saved_A_first_sets'] = prog['sessions']['A']['exercises'][0]['sets']
        out['saved_A_last'] = prog['sessions']['A']['exercises'][-1]['name']
        out['saved_week2_run'] = prog['runs'][1]
        out['tennisDays_removed'] = 'tennisDays' not in prog
        # friday shows padel
        pg.goto('http://localhost:8765/index.html#week'); pg.wait_for_timeout(1200)
        pg.screenshot(path='test/s_plan.png', full_page=True)
        out['plan_has_padel'] = 'Padel' in pg.inner_text('#app')
        # friends
        pg.goto('http://localhost:8765/index.html#friends'); pg.wait_for_timeout(1500)
        pg.screenshot(path='test/s_friends.png', full_page=True)
        txt = pg.inner_text('#app')
        out['friends_board'] = 'Omar' in txt and 'Level 4' in txt
        out['request_in'] = 'wants a copy of' in txt
        pg.click('[data-fx=cheer]'); pg.wait_for_timeout(500)
        pg.click('[data-fx=share]'); pg.wait_for_timeout(500)
        pg.click('[data-fx=fmenu]'); pg.wait_for_timeout(200)
        pg.click('[data-fx=ask]'); pg.wait_for_timeout(200)
        pg.click('[data-fx=askgo]'); pg.wait_for_timeout(500)
        out['writes'] = [(w[0], w[1]) for w in writes]
        out['stats_written'] = any(w[1] == 'stats' for w in writes)
        out['errors'] = errs[:6]
        b.close()
    for k, v in out.items(): print(f'{k}: {v}')

run()
