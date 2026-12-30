import re, json, time
exec(open('test/e2e.py').read().split('def run():')[0])
NOW=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
EV=[{"id":11,"user_id":FRIEND,"day":time.strftime('%Y-%m-%d'),"key":"gym","kind":"gym","text":"finished Push day 💪","created_at":NOW}]
MSGS=[{"id":1,"from_user":FRIEND,"to_user":ME,"body":"Gym tomorrow?","created_at":NOW,"read_at":None}]
def h2(route):
    req=route.request;u=req.url;m=req.method
    if '/rpc/chat_threads' in u: return route.fulfill(json=[{"friend":FRIEND,"last_body":"Gym tomorrow?","last_at":NOW,"last_from_me":False,"unread":1}])
    if '/rpc/mark_read' in u: writes.append(('rpc','mark_read',req.post_data)); return route.fulfill(status=204,body='')
    if '/rest/v1/events' in u:
        if m=='GET': return route.fulfill(json=EV)
        writes.append(('POST','events',json.loads(req.post_data))); return route.fulfill(status=201,json=[])
    if '/rest/v1/reactions' in u:
        if m=='GET': return route.fulfill(json=[{"event_id":11,"user_id":FRIEND,"emoji":"🔥"}])
        writes.append((m,'reactions',req.post_data)); return route.fulfill(status=201,json=[])
    if '/rest/v1/messages' in u:
        if m=='GET': return route.fulfill(json=MSGS)
        b=json.loads(req.post_data); writes.append(('POST','messages',b))
        return route.fulfill(status=201,json={"id":2,"from_user":ME,"to_user":b['to_user'],"body":b['body'],"created_at":NOW,"read_at":None})
    return handle(route)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);pg.add_init_script("try{localStorage.setItem('rs_seen','1')}catch(e){}")
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route(SB+'/**',h2);pg.route(re.compile(r'https://fonts\..*'),lambda r:r.abort())
    pg.goto('http://localhost:8765/test/blank.html');state['programs']=pg.evaluate(H+';window.__FX.program')
    pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(600)
    pg.fill('input[name=email]','y@x.com');pg.fill('input[name=pw]','goodpass1');pg.click('.go');pg.wait_for_timeout(2000)
    print('today msg banner:', 'new message' in pg.inner_text('#app'))
    pg.screenshot(path='test/s_today2.png')
    pg.goto('http://localhost:8765/index.html#friends');pg.wait_for_timeout(1800)
    pg.screenshot(path='test/s_friends2.png',full_page=True)
    t=pg.inner_text('#app');print('feed:', 'finished Push day' in t)
    pg.click('[data-fx=react][data-e="💪"]');pg.wait_for_timeout(400)
    pg.click('[data-fx=fmenu]');pg.wait_for_timeout(200)
    pg.click('[data-fx=nudge]');pg.wait_for_timeout(400)
    pg.click('[data-fx=tab][data-v=chats]');pg.wait_for_timeout(300)
    pg.screenshot(path='test/s_chats.png',full_page=True)
    pg.click('.threads a');pg.wait_for_timeout(1200)
    print('chat shows msg:', 'Gym tomorrow?' in pg.inner_text('#app'), 'tabs hidden:', pg.evaluate("getComputedStyle(document.querySelector('nav.tabs')).display"))
    pg.fill('#chtxt','Yes, 7:30!');pg.click('.chrow .btn');pg.wait_for_timeout(600)
    pg.click('[data-fx=quick]');pg.wait_for_timeout(600)
    pg.screenshot(path='test/s_chat.png')
    print('writes:',[(w[0],w[1]) for w in writes])
    print('events posted:',[w[2] for w in writes if w[1]=='events'][:1])
    print('errors:',errs)
    b.close()
