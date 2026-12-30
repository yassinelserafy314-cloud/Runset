import re
exec(open('test/e2e.py').read().split('def run():')[0])
def h3(route):
    if '/rpc/vapid_public_key' in route.request.url: return route.fulfill(json="BO11JAJSAzGhZaWPJnfZ6NHxzhpHM2XA2sP1IV8YkFERoZYfw3sZUyKfxqy1SwU1ptLHld0omDDvBx9ynQ1EAs8")
    return handle(route)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');ctx=b.new_context(viewport={'width':390,'height':844});ctx.grant_permissions(['notifications'],origin='http://localhost:8765');pg=ctx.new_page()
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1')}catch(e){}")
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route(SB+'/**',h3);pg.route(re.compile(r'https://fonts\..*'),lambda r:r.abort())
    pg.goto('http://localhost:8765/test/blank.html');state['programs']=pg.evaluate(H+';window.__FX.program')
    pg.goto('http://localhost:8765/index.html#settings-account');pg.wait_for_timeout(600)
    pg.fill('input[name=email]','y@x.com');pg.fill('input[name=pw]','goodpass1');pg.click('.go');pg.wait_for_timeout(2000)
    print('sw registered:',pg.evaluate("navigator.serviceWorker.getRegistrations().then(r=>r.length)"))
    pg.click('#pushbtn');pg.wait_for_timeout(4000)
    print('status:',pg.inner_text('#pushst'))
    print('subs writes:',[w[1] for w in writes if w[1]=='push_subscriptions'])
    print('errors:',errs)
    b.close()
