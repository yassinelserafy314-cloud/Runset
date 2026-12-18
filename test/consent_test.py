import json, re, sys
sys.argv=['x']
exec(open('test/e2e.py').read().split('def run():')[0])
def handle2(route):
    u=route.request.url
    if '/oauth/authorizations/abc123/consent' in u: return route.fulfill(json={"redirect_url":"http://localhost:8765/test/blank.html?code=XYZ"})
    if '/oauth/authorizations/abc123' in u: return route.fulfill(json={"authorization_id":"abc123","client":{"id":"c1","name":"Claude"},"redirect_uri":"https://claude.ai/api/mcp/auth_callback","scope":"email"})
    if '/user/oauth/grants' in u: return route.fulfill(json=[{"client_id":"c1","client_name":"Claude"}]) if route.request.method=='GET' else route.fulfill(status=204,body='')
    return handle(route)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);pg.add_init_script("try{localStorage.setItem('rs_seen','1')}catch(e){}")
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route(SB+'/**',handle2);pg.route(re.compile(r'https://fonts\..*'),lambda r:r.abort())
    pg.goto('http://localhost:8765/oauth/consent/?authorization_id=abc123');pg.wait_for_timeout(700)
    pg.fill('input[name=email]','y@x.com');pg.fill('input[name=pw]','goodpass1');pg.click('.go');pg.wait_for_timeout(1200)
    pg.screenshot(path='test/s_consent.png',full_page=True)
    print('consent shown:','Connect Claude to Runset' in pg.inner_text('body'))
    pg.click('#ok');pg.wait_for_timeout(1000)
    print('redirected:',pg.url)
    pg.goto('http://localhost:8765/index.html#settings');pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelectorAll('details.sgrp').forEach(d=>d.open=true)");pg.click('[data-rs=grants]');pg.wait_for_timeout(700)
    print('grants:',pg.inner_text('#grants'))
    pg.on('dialog',lambda d:d.accept());pg.click('[data-rs=revoke]');pg.wait_for_timeout(600)
    print('after revoke:',repr(pg.inner_text('#grants')))
    print('errors:',errs)
    b.close()
