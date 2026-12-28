"""Live Activity interval timer: the app hands the server the rest of the schedule once the Live Activity has a push token,
re-sends it after Skip, and clears it on Stop. Dates in the schedule are seconds since 2001 (how the iPhone reads them)."""
import re, json, time, sys, os
exec(open('test/e2e.py').read().split('def run():')[0])
MOCK = """
window.__calls=[];window.__lt=null;const rec=(p,m)=>a=>{window.__calls.push([p,m,a]);return Promise.resolve({live:true})};
window.Capacitor={isNativePlatform:()=>true,getPlatform:()=>'ios',Plugins:{
  RunsetNative:{setWidget:rec('rn','setWidget'),liveStart:rec('rn','liveStart'),liveUpdate:rec('rn','liveUpdate'),liveEnd:rec('rn','liveEnd'),
    addListener:(n,f)=>{if(n==='liveToken')window.__lt=f;return {remove(){}}}},
  Haptics:{impact:rec('h','impact'),notification:rec('h','notification'),selectionChanged:rec('h','select')}}};
"""
rpcs = []
def live_rpc(route):
    name = route.request.url.split('/rpc/')[1].split('?')[0]
    rpcs.append((name, json.loads(route.request.post_data or '{}'), time.time() * 1000))
    route.fulfill(status=200, body='1' if name == 'live_schedule' else 'null', content_type='application/json')

res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}" + MOCK)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', handle); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.route(re.compile(r'.*/rest/v1/rpc/live_(schedule|clear).*'), live_rpc)
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(400)
    pg.fill('input[name=email]', 'y@x.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(3000)
    t0 = pg.evaluate("Date.now()")
    pg.evaluate("startTimer([{l:'Run',s:6,hi:1},{l:'Walk',s:4},{l:'Run',s:6,hi:1}],null,'Run / walk')"); pg.wait_for_timeout(300)
    res['no_token_no_rpc'] = len(rpcs) == 0
    res['listener'] = pg.evaluate("typeof window.__lt") == 'function'
    pg.evaluate("window.__lt({token:'" + 'ab' * 32 + "'})"); pg.wait_for_timeout(400)
    sch = [r for r in rpcs if r[0] == 'live_schedule']
    res['scheduled_on_token'] = len(sch) == 1
    if sch:
        a = sch[0][1]; steps = a['p_steps']
        res['token_sent'] = a['p_token'] == 'ab' * 32
        res['steps'] = [(s['state']['label'], s['state']['step'], s.get('final', False)) for s in steps]
        R = 978307200
        # first change: Walk starts 6 s after start, sent 2 s early; its countdown runs 4 s
        w = steps[0]
        res['walk_at_ok'] = abs(w['at'] - (t0 + 6000 - 2000)) < 600
        res['walk_dates_ok'] = abs((w['state']['startedAt'] + R) * 1000 - (t0 + 6000)) < 600 and abs(w['state']['endsAt'] - w['state']['startedAt'] - 4) < 0.01
        res['final_ok'] = steps[-1].get('final') is True and abs(steps[-1]['at'] - (t0 + 16000)) < 600
    n = len(rpcs)
    pg.evaluate("document.querySelector('#timer [data-a=tskip]').click()"); pg.wait_for_timeout(600)
    sk = [r for r in rpcs[n:] if r[0] == 'live_schedule']
    res['rescheduled_after_skip'] = bool(sk) and [s['state']['label'] for s in sk[-1][1]['p_steps']] == ['Run', 'Timer done']
    pg.evaluate("document.querySelector('#timer [data-a=tstop]').click()"); pg.wait_for_timeout(400)
    res['cleared_on_stop'] = any(r[0] == 'live_clear' for r in rpcs)
    res['live_end'] = 'liveEnd' in [c[1] for c in pg.evaluate('window.__calls') if c[0] == 'rn']
    # a rest timer (one phase) only schedules the end
    rpcs.clear()
    pg.evaluate("startTimer([{l:'Rest · Squat',s:90}],null,'Gym A')"); pg.wait_for_timeout(200)
    pg.evaluate("window.__lt({token:'" + 'cd' * 32 + "'})"); pg.wait_for_timeout(400)
    rs = [r for r in rpcs if r[0] == 'live_schedule']
    res['rest_only_end'] = bool(rs) and [(s['state']['label'], s.get('final', False)) for s in rs[0][1]['p_steps']] == [('Rest is over', True)]
    pg.evaluate("document.querySelector('#timer [data-a=tstop]').click()"); pg.wait_for_timeout(300)
    res['errors'] = errs
    b.close()
for k, v in res.items(): print(f'{k}: {v}')
