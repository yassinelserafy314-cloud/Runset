"""Phase 1 polish: readiness card states, log-as-planned, finish highlight, share card, undo, field errors, offline."""
import re, json, time, sys, os
exec(open('test/e2e.py').read().split('def run():')[0])
OUT='/tmp/p1'; os.makedirs(OUT, exist_ok=True)
NOWHOOP=True
def h4(route):
    u=route.request.url
    if '/rest/v1/health_daily' in u: return route.fulfill(json=[])
    return handle(route)
res={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    pg=ctx.new_page();pg.add_init_script("try{localStorage.setItem('rs_seen','1');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}")
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route(SB+'/**',h4);pg.route(re.compile(r'https://fonts\..*'),lambda r:r.abort())
    pg.goto('http://localhost:8765/test/blank.html');state['programs']=pg.evaluate(H+';window.__FX.program')
    pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(400)
    pg.fill('input[name=email]','y@x.com');pg.fill('input[name=pw]','goodpass1');pg.click('.go');pg.wait_for_timeout(2500)
    t=pg.inner_text('#app');res['ask']='How are you today?' in t
    pg.click('.rdy [data-a=ckopen]');pg.wait_for_timeout(500)
    for f,v in [('energy','4'),('sore','2')]: pg.click(f'.cksheet [data-f="check.{f}"][data-v="{v}"]');pg.wait_for_timeout(150)
    pg.click('.cksheet .btn.acc');pg.wait_for_timeout(500)
    t=pg.inner_text('.rdy');res['ck']=t.replace('\n',' | ');pg.screenshot(path=OUT+'/rdy_ck.png',clip={'x':0,'y':0,'width':390,'height':420})
    # go to a gym day
    for i in range(7):
        if pg.query_selector('[data-a=open][data-k=gym]'):break
        pg.click('[data-a=day][data-v="1"]');pg.wait_for_timeout(300)
    pg.click('[data-a=open][data-k=gym]');pg.wait_for_timeout(500)
    res['logall_btn']=pg.inner_text('[data-a=logall]') if pg.query_selector('[data-a=logall]') else None
    pg.click('.set .chk');pg.wait_for_timeout(300)
    res['tick_drawn']=pg.evaluate("!!document.querySelector('.set.on .chk.pop .tick')")
    pg.evaluate("document.querySelectorAll('#timer [data-a=tstop]').forEach(b=>b.click())")
    # some weekdays' sessions have no starting weights yet: fill empty sets so Log all has something to log (any day works)
    pg.evaluate("document.querySelectorAll('.set[data-bin=sets]:not(.on) input').forEach(i=>{if(!i.value.trim()){i.value='10';i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}))}})");pg.wait_for_timeout(200)
    pg.click('[data-a=logall]');pg.wait_for_timeout(400)
    res['after_logall']=pg.evaluate("[document.querySelectorAll('.set[data-bin=sets].on').length,document.querySelectorAll('.set[data-bin=sets]').length]")
    res['toast']=pg.inner_text('#toasts')
    pg.screenshot(path=OUT+'/gym_logall.png')
    pg.click('#toasts button');pg.wait_for_timeout(300)
    res['after_undo']=pg.evaluate("document.querySelectorAll('.set[data-bin=sets].on').length")
    pg.click('[data-a=logall]');pg.wait_for_timeout(300)
    pg.click('[data-a=finish]');pg.wait_for_timeout(300)
    res['fresh']=pg.evaluate("!!document.querySelector('.item.done.fresh')")
    res['fin_sheet']=pg.evaluate("(document.querySelector('.finsheet h2')||{}).textContent||''")
    res['fin_sets']=pg.evaluate("(document.querySelector('.finst b')||{}).textContent||''")
    res['share_link']=bool(pg.query_selector('.finsheet [data-a=card][data-k=gym]'))
    if res['fin_sheet']!='Session done': errs.append('no finish sheet after Finish session')
    if not res['share_link']: errs.append('finish sheet has no share button')
    pg.screenshot(path=OUT+'/gym_done.png',clip={'x':0,'y':0,'width':390,'height':700})
    # share card -> fallback sheet (no navigator.share files in headless)
    pg.click('.finsheet [data-a=card][data-k=gym]');pg.wait_for_timeout(2500)
    src=pg.evaluate("(document.querySelector('#cardsh img')||{}).src||''")
    res['card']=bool(src)
    if src:
        data=pg.evaluate("fetch(document.querySelector('#cardsh img').src).then(r=>r.arrayBuffer()).then(b=>Array.from(new Uint8Array(b)))")
        open(OUT+'/card.png','wb').write(bytes(data))
        pg.click('[data-cardx]')
    # goal form field error
    pg.goto('http://localhost:8765/index.html#progress-goals');pg.wait_for_timeout(800)
    pg.click('[data-a=gladd]');pg.wait_for_timeout(200);pg.click('[data-a=glt][data-v=event]');pg.wait_for_timeout(200)
    pg.click('[data-a=glsave]');pg.wait_for_timeout(300)
    res['ferr']=pg.inner_text('.ferr') if pg.query_selector('.ferr') else None
    res['invalid']=pg.evaluate("document.getElementById('glname').getAttribute('aria-invalid')")
    pg.fill('#glname','Club cup');pg.wait_for_timeout(100)
    res['ferr_cleared']=not pg.query_selector('.ferr')
    # offline
    ctx.set_offline(True);pg.wait_for_timeout(300)
    res['netbar']=bool(pg.query_selector('#netbar'))
    ctx.set_offline(False);pg.wait_for_timeout(500)
    res['netbar_gone']=not pg.query_selector('#netbar:not(.out)')
    print(json.dumps(res,indent=1));print('errors',errs);b.close()
