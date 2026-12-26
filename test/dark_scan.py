"""Dark mode scan: lists visible elements with a light background or dark text that stayed light-theme colors."""
import re, json, time, sys, os
exec(open('test/e2e.py').read().split('def run():')[0])
state['settings']['ai'] = {'on': True, 'v': 2, 'at': '2026-12-20T10:00:00Z'}
JS = r"""(()=>{const lum=c=>{const m=c.match(/rgba?\(([^)]+)\)/);if(!m)return null;const p=m[1].split(',').map(Number);const a=p.length>3?p[3]:1;return{l:(0.2126*p[0]+0.7152*p[1]+0.0722*p[2])/255,a}};
const out=[];const seen=new Set();for(const e of document.querySelectorAll('body *')){const r=e.getBoundingClientRect();if(r.width<16||r.height<12)continue;const cs=getComputedStyle(e);if(cs.visibility==='hidden'||cs.display==='none'||+cs.opacity===0)continue;
const bg=lum(cs.backgroundColor),fg=lum(cs.color);let why='';
if(bg&&bg.a>0.5&&bg.l>0.8)why='light bg '+cs.backgroundColor;
else if(fg&&fg.l<0.25&&fg.a>0.5&&e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))why='dark text '+cs.color;
if(!why)continue;if(e.closest('svg'))continue;const key=(e.className&&e.className.baseVal===undefined?e.className:'')+'|'+e.tagName+'|'+why;if(seen.has(key))continue;seen.add(key);
out.push(e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/).join('.'):'')+' :: '+why+' :: '+(e.textContent||'').trim().slice(0,40))}return out})()"""
def h7(route):
    u = route.request.url
    if '/rest/v1/coach_messages' in u and route.request.method == 'GET': return route.fulfill(json=[{"role":"user","content":"Hi","created_at":"2026-12-26T10:00:00Z"},{"role":"assistant","content":"Hello","created_at":"2026-12-26T10:00:05Z"}])
    return handle(route)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_theme','dark')}catch(e){}")
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', h7); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(400)
    print('== login'); [print(' ', x) for x in pg.evaluate(JS)]
    pg.fill('input[name=email]', 'y@x.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(2500)
    def scan(name):
        pg.wait_for_timeout(800); r = pg.evaluate(JS); print('==', name, len(r)); [print(' ', x) for x in r]
    scan('today (check-in sheet may be open)')
    for v in ['week', 'friends', 'progress', 'settings', 'pup', 'build', 'coach', 'intake']:
        pg.goto('http://localhost:8765/index.html#' + v); scan(v)
    pg.goto('http://localhost:8765/index.html#friends'); pg.wait_for_timeout(800)
    t = pg.query_selector('[href^="#chat"]')
    if t: t.click(); scan('friend chat')
    pg.goto('http://localhost:8765/index.html#today'); pg.wait_for_timeout(800)
    for i in range(7):
        if pg.query_selector('[data-a=open][data-k=gym]'): break
        pg.click('[data-a=day][data-v="1"]'); pg.wait_for_timeout(300)
    btn = pg.query_selector('[data-a=open][data-k=gym]')
    if btn:
        btn.click(); scan('gym')
        v = pg.query_selector('[data-vid]') or pg.query_selector('.vbtn')
        if v: v.click(); scan('video sheet')
    print('errors', errs); b.close()
