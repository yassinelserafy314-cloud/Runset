"""Bad network: (1) the server starts failing in the middle of a session (500s and dropped connections), then every tab
is opened and the same buttons as the sweep are clicked; (2) a cold start where nothing answers. The app must not throw
(page errors or unhandled promise rejections) and must not stay on a spinner: each screen ends on content or a message."""
import re, json, time, os, random
exec(open('test/e2e.py').read().split('def run():')[0])
MODE = {'fail': False}
def flaky(route):
    if MODE['fail']:
        u = route.request.url
        if '/auth/v1/' in u and 'token' in u: return handle(route)
        return route.abort('failed') if random.random() < 0.5 else route.fulfill(status=500, json={"message": "server error", "code": "XX000"})
    return handle(route)
INIT = "try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s);const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){};window.__rej=[];addEventListener('unhandledrejection',e=>window.__rej.push(String(e.reason&&(e.reason.stack||e.reason.message)||e.reason).slice(0,300)))" % json.dumps(json.dumps(session))
TABS = ['today', 'week', 'progress', 'pup', 'settings', 'friends', 'chat-' + FRIEND, 'build', 'today']
res = {'pageerrors': [], 'rejections': [], 'stuck': []}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(INIT)
    pg.on('pageerror', lambda e: res['pageerrors'].append(str(e)[:300])); pg.on('dialog', lambda d: d.dismiss())
    pg.route(SB + '/**', flaky); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(2500)
    for sel in ['#pname']:
        if pg.query_selector(sel): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.wait_for_timeout(300)
    MODE['fail'] = True
    for t in TABS:
        pg.evaluate("location.hash='%s'" % t); pg.wait_for_timeout(1800)
        # tap a few things that talk to the server
        for sel in ['[data-a=done]', '[data-fx=quick]', '[data-fx=cheer]', '[data-a=refresh]', '[data-rs=whoopsync]', '[data-a=ckopen]']:
            q = pg.query_selector('#app ' + sel)
            if q and q.is_visible():
                try: q.click(timeout=1000); pg.wait_for_timeout(500)
                except Exception: pass
                c = pg.query_selector('.finsheet [data-a=finclose]')
                if c: c.click(); pg.wait_for_timeout(300)
        pg.wait_for_timeout(1500)
        txt = pg.inner_text('#app')
        if re.search(r'Loading…|Loading your program', txt) and not re.search(r'Can’t|Couldn’t|connection', txt):
            res['stuck'].append(t)
    pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(2000)
    res['rejections'] += pg.evaluate("window.__rej")
    res['after_failures_today'] = pg.inner_text('#app')[:160].replace('\n', ' | ')
    pg.close()
    # cold start with nothing answering
    MODE['fail'] = True
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(INIT)
    pg.on('pageerror', lambda e: res['pageerrors'].append('cold: ' + str(e)[:300]))
    pg.route(SB + '/**', flaky); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(12500)
    res['cold_offline_today'] = pg.inner_text('#app')[:220].replace('\n', ' | ')
    res['rejections'] += ['cold: ' + x for x in pg.evaluate("window.__rej")]
    b.close()
for k, v in res.items(): print(f'{k}: {v}')
