"""iPhone bridge with a fake Capacitor: widget snapshot, Live Activity timer calls, haptics, share card hidden."""
import re, json, time, sys, os
exec(open('test/e2e.py').read().split('def run():')[0])
MOCK = """
window.__calls=[];const rec=(p,m)=>a=>{window.__calls.push([p,m,a]);return Promise.resolve({live:true})};
window.Capacitor={isNativePlatform:()=>true,getPlatform:()=>'ios',Plugins:{
  RunsetNative:{setWidget:rec('rn','setWidget'),liveStart:rec('rn','liveStart'),liveUpdate:rec('rn','liveUpdate'),liveEnd:rec('rn','liveEnd')},
  Haptics:{impact:rec('h','impact'),notification:rec('h','notification'),selectionChanged:rec('h','select')}}};
"""
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}" + MOCK)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', handle); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(400)
    pg.fill('input[name=email]', 'y@x.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(3000)
    calls = pg.evaluate('window.__calls')
    w = [c for c in calls if c[1] == 'setWidget']
    res['widget_calls'] = len(w)
    if w: res['snap'] = json.loads(w[-1][2]['json'])
    res['share_hidden'] = pg.query_selector('[data-a=card]') is None
    for i in range(7):
        if pg.query_selector('[data-a=open][data-k=gym]'): break
        pg.click('[data-a=day][data-v="1"]'); pg.wait_for_timeout(300)
    pg.click('[data-a=open][data-k=gym]'); pg.wait_for_timeout(400)
    pg.evaluate('window.__calls=[]')
    pg.click('.set .chk'); pg.wait_for_timeout(500)
    calls = pg.evaluate('window.__calls')
    res['tick_haptic'] = [c[1] for c in calls if c[0] == 'h']
    ls = [c for c in calls if c[1] == 'liveStart']
    res['live_start'] = ls[0][2] if ls else None
    pg.evaluate("document.querySelector('#timer [data-a=tadd]').click()"); pg.wait_for_timeout(200)
    res['after_add'] = [c[1] for c in pg.evaluate('window.__calls') if c[0] == 'rn'][-1]
    pg.evaluate("document.querySelector('#timer [data-a=tstop]').click()"); pg.wait_for_timeout(200)
    res['after_stop'] = 'liveEnd' in [c[1] for c in pg.evaluate('window.__calls') if c[0] == 'rn']
    pg.goto('http://localhost:8765/index.html#settings-profile'); pg.wait_for_timeout(800)
    res['haptics_setting'] = pg.query_selector('[data-k=haptics]') is not None
    print(json.dumps(res, indent=1, default=str)); print('errors', errs); b.close()
