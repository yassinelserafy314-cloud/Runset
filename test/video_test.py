import re, json, time
exec(open('test/e2e.py').read().split('def run():')[0])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);pg.add_init_script("try{localStorage.setItem('rs_seen','1');const d=new Date(),q=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+q(d.getMonth()+1)+'-'+q(d.getDate()))}catch(e){}")
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    saved=[]
    def h(route):
        r=route.request
        if '/rest/v1/programs' in r.url and r.method in('POST','PATCH'): saved.append(r.post_data or '')
        return handle(route)
    pg.route(SB+'/**',h);pg.route(re.compile(r'https://fonts\..*'),lambda r:r.abort());pg.route(re.compile(r'https://www\.youtube-nocookie\.com/.*'),lambda r:r.fulfill(body='<html><body style="background:#222;color:#fff;font:20px sans-serif;display:grid;place-items:center;height:100vh">YouTube player</body></html>',content_type='text/html'))
    pg.goto('http://localhost:8765/test/blank.html');state['programs']=pg.evaluate(H+';window.__FX.program')
    pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(500)
    pg.fill('input[name=email]','y@x.com');pg.fill('input[name=pw]','goodpass1');pg.click('.go');pg.wait_for_timeout(2500)
    for i in range(8):
        if pg.query_selector('[data-a=open][data-k=gym]'): break
        pg.click('[data-a=day][data-v="1"]');pg.wait_for_timeout(300)
    pg.click('[data-a=pv][data-k=gym]');pg.wait_for_timeout(300)
    print('preview buttons:',len(pg.query_selector_all('.pv .vbtn')))
    pg.click('[data-a=open][data-k=gym]');pg.wait_for_timeout(400)
    btns=pg.query_selector_all('.ex .vbtn');print('session buttons:',len(btns),'with video:',len(pg.query_selector_all('.ex .vbtn:not(.no)')))
    btns[0].scroll_into_view_if_needed();btns[0].click();pg.wait_for_timeout(600)
    fr=pg.query_selector('#vsheet iframe');print('iframe:',fr and fr.get_attribute('src'))
    pg.screenshot(path='test/s_vid.png')
    pg.click('[data-vedit]');pg.wait_for_timeout(200);pg.fill('#vurl','https://www.youtube.com/shorts/8fXfwG4ftaQ');pg.click('[data-vsave]');pg.wait_for_timeout(800)
    fr=pg.query_selector('#vsheet iframe');print('after save:',fr and fr.get_attribute('src'),'| saved has video:',any('8fXfwG4ftaQ' in x for x in saved))
    pg.click('[data-vclose]');pg.wait_for_timeout(200);print('closed:',pg.query_selector('#vsheet') is None)
    nv=pg.query_selector('.ex .vbtn.no')
    if nv: nv.click();pg.wait_for_timeout(300);print('no-video sheet:',pg.inner_text('#vsheet')[:120].replace('\n',' | '));pg.screenshot(path='test/s_vid2.png')
    print('errors',errs);b.close()
