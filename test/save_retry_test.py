"""Saving with a weak connection: the first saves fail while the phone is online; the app must retry by itself and end
on Saved, with the change on the server."""
import re, json, time
exec(open('test/e2e.py').read().split('def run():')[0])
N = {'fails': 2, 'posts': 0}
def h(route):
    u = route.request.url
    if '/rest/v1/rpc/save_log' in u:
        N['posts'] += 1
        if N['fails'] > 0:
            N['fails'] -= 1; return route.fulfill(status=503, json={"message": "unavailable"})
    return handle(route)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s);const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}" % json.dumps(json.dumps(session)))
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', h); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(2500)
    if pg.query_selector('#pname'): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const {M,touch,today}=rsTrk;const l=M(today());l.habits=l.habits||{};l.habits.water=1;touch(today())})()"); pg.wait_for_timeout(1500)
    first = pg.evaluate("(document.getElementById('save')||{}).textContent||''")
    pg.wait_for_timeout(18000)
    last = pg.evaluate("(document.getElementById('save')||{}).textContent||''")
    print('after first failure:', first, '| after retries:', last, '| saves tried:', N['posts'])
    clean = pg.evaluate("(()=>{const {S,today}=rsTrk;return !S.dirty[today()]})()")
    print('retried and saved:', N['posts'] >= 3 and clean)
    print('errors', errs); b.close()
