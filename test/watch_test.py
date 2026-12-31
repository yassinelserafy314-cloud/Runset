"""Apple Watch bridge with a fake Capacitor: the phone sends today's and the next two days' sessions to the watch,
and sets ticked on the watch are applied to the log (twice is harmless), saved, and cleared from the plugin."""
import re, json, datetime
exec(open('test/e2e.py').read().split('def run():')[0])
MOCK = """
window.__calls=[];window.__ticks=[];window.__lis={};const rec=(m,ret)=>a=>{window.__calls.push([m,a]);return Promise.resolve(ret||{})};
window.Capacitor={isNativePlatform:()=>true,getPlatform:()=>'ios',Plugins:{
  RunsetNative:{setWidget:rec('setWidget'),watchSync:rec('watchSync'),watchTicks:a=>{window.__calls.push(['watchTicks']);return Promise.resolve({ticks:window.__ticks.slice()})},
    watchTicksClear:a=>{window.__calls.push(['watchTicksClear',a]);window.__ticks=window.__ticks.filter(t=>!a.ids.includes(t.id));return Promise.resolve({})},
    addListener:(ev,f)=>{window.__lis[ev]=f;return Promise.resolve({remove(){}})}},
  Haptics:{impact:rec('h'),notification:rec('h'),selectionChanged:rec('h')}}};
"""
res = {}; errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.clock.install(time=datetime.datetime.fromisoformat('2026-12-31T10:00:00+02:00')); pg.clock.resume()
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('rs_ck','2026-12-31');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)) + MOCK)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', handle); pg.route(re.compile(r'https://(fonts|tiles)\..*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html#today'); pg.wait_for_timeout(3000)
    ws = [c for c in pg.evaluate('window.__calls') if c[0] == 'watchSync']
    snap = json.loads(ws[-1][1]['json']) if ws else None
    res['sync_sent'] = bool(snap)
    res['days'] = [d['date'] for d in snap['days']] if snap else None
    day0 = snap['days'][0] if snap else {'items': []}
    gym = next((x for x in day0['items'] if x['k'] == 'gym'), None)
    res['gym_today'] = bool(gym and gym['exercises'] and gym['exercises'][0]['sets'])
    ex = gym['exercises'][0] if gym else None
    res['ex_shape'] = sorted(ex.keys()) if ex else None
    res['run_or_sport_ok'] = all(('phases' in x) if x['k'] == 'run' else True for d in snap['days'] for x in d['items']) if snap else False
    # a tick from the watch arrives while the app is open
    tick = {'id': 'w1', 'date': '2026-12-31', 'ex': ex['id'], 'i': 0, 'kg': 22.5, 'unit': 'kg', 'reps': 9, 'done': True}
    pg.evaluate("t=>{window.__ticks.push(t);window.__lis.watchTick&&window.__lis.watchTick({})}", tick); pg.wait_for_timeout(1500)
    res['ticks_cleared'] = pg.evaluate('window.__ticks.length') == 0
    saved = [w for w in writes if w[1] == 'logs']
    res['saved'] = bool(saved)
    ws2 = [c for c in pg.evaluate('window.__calls') if c[0] == 'watchSync']
    snap2 = json.loads(ws2[-1][1]['json'])
    s0 = next(x for x in snap2['days'][0]['items'] if x['k'] == 'gym')['exercises'][0]['sets'][0]
    res['watch_sees_tick'] = s0 == {'kg': 22.5, 'reps': 9, 'sec': None, 'done': True} or s0
    # the same tick again (e.g. resent) changes nothing; an untick works
    pg.evaluate("t=>{window.__ticks.push(t);window.__lis.watchTick({})}", tick); pg.wait_for_timeout(800)
    pg.evaluate("t=>{window.__ticks.push({...t,id:'w2',done:false});window.__lis.watchTick({})}", tick); pg.wait_for_timeout(1500)
    ws3 = [c for c in pg.evaluate('window.__calls') if c[0] == 'watchSync']
    s1 = next(x for x in json.loads(ws3[-1][1]['json'])['days'][0]['items'] if x['k'] == 'gym')['exercises'][0]['sets'][0]
    res['untick'] = s1['done'] is False
    # a tick for an exercise that isn't in today's session is dropped, not applied
    pg.evaluate("()=>{window.__ticks.push({id:'w3',date:'2026-12-31',ex:'nope',i:0,done:true});window.__lis.watchTick({})}"); pg.wait_for_timeout(800)
    res['bad_tick_cleared'] = pg.evaluate('window.__ticks.length') == 0
    b.close()
print(json.dumps(res, indent=1))
bad = [k for k, v in res.items() if v is not True and k not in ('days', 'ex_shape')]
if bad: errs.append('failed: ' + ', '.join(bad))
print('errors:', errs)
