import re, json, time
exec(open('test/e2e.py').read().split('def run():')[0])
T=time.strftime('%Y-%m-%d'); import datetime
days=[(datetime.date.today()-datetime.timedelta(days=i)).isoformat() for i in range(6,-1,-1)]
HDR=[{"day":d,"recovery":v,"hrv":50+i,"rhr":58,"sleep_hours":7.2,"sleep_perf":88,"strain":11.3+i/3,"calibrating":False} for i,(d,v) in enumerate(zip(days,[71,55,30,64,82,45,28]))]
def h4(route):
    u=route.request.url
    if '/rest/v1/health_daily' in u: return route.fulfill(json=HDR)
    if '/rpc/whoop_status' in u: return route.fulfill(json=[{"connected":True,"connected_at":"2026-12-14T18:00:00Z","last_sync":"2026-12-14T18:30:00Z","last_error":None}])
    if '/functions/v1/whoop/sync' in u: return route.fulfill(json={"days":7})
    return handle(route)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);pg.add_init_script("try{localStorage.setItem('rs_seen','1')}catch(e){}")
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route(SB+'/**',h4);pg.route(re.compile(r'https://fonts\..*'),lambda r:r.abort())
    pg.goto('http://localhost:8765/test/blank.html');state['programs']=pg.evaluate(H+';window.__FX.program')
    pg.goto('http://localhost:8765/index.html?whoop=connected');pg.wait_for_timeout(500)
    pg.fill('input[name=email]','y@x.com');pg.fill('input[name=pw]','goodpass1');pg.click('.go');pg.wait_for_timeout(2500)
    t=pg.inner_text('#app');print('rec card:', 'Readiness · Red' in t and 'Go easy today' in t, 'HRV' in t)
    pg.screenshot(path='test/s_rec.png')
    pg.goto('http://localhost:8765/index.html#settings-connections');pg.wait_for_timeout(2000)
    print('settings:', pg.inner_text('#whoopbtn'), '|', pg.inner_text('#whoopst'))
    pg.click('[data-rs=whoopsync]');pg.wait_for_timeout(800)
    print('errors',errs);b.close()
