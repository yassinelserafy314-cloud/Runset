from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);pg.add_init_script("try{localStorage.setItem('rs_seen','1')}catch(e){}")
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.*/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/start/?invite=6c5017af3a8d');pg.wait_for_timeout(600)
    print('cta href:',pg.get_attribute('#go','href'),'invite banner:',pg.is_visible('#inv'))
    pg.screenshot(path='test/s_start.png',full_page=True);print('errors',errs);b.close()
