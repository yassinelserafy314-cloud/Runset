"""Reports page: only shown when the server says this is the owner's account (admin_check); lists reports with the
messages as plain text; Dismiss calls admin_dismiss_report; Remove user needs a second tap before admin_remove_user."""
import re, json, datetime
exec(open('test/e2e.py').read().split('def run():')[0])
REPORTS = [{"id": 7, "created_at": "2026-12-30T18:05:00Z", "status": "open", "reason": "Rude <b>messages</b>", "reporter": "u1", "reporter_name": "Sara",
            "reported": "u2", "reported_name": "Troll<script>", "reported_total": 2,
            "context": [{"from": "reported", "body": "<img src=x onerror=alert(1)> hey", "at": "2026-12-30T18:00:00Z"}, {"from": "reporter", "body": "stop", "at": "2026-12-30T18:01:00Z"}]}]
def run(admin):
    res = {}; errs = []; calls = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 390, 'height': 844})
        pg.clock.install(time=datetime.datetime.fromisoformat('2026-12-31T10:00:00+02:00')); pg.clock.resume()
        pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('rs_ck','2026-12-31');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)))
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: (errs.append('dialog: ' + d.message), d.dismiss()))
        def hh(route):
            u = route.request.url
            if '/rest/v1/rpc/admin_' in u:
                name = u.split('/rpc/')[1].split('?')[0]; calls.append((name, route.request.post_data))
                if name == 'admin_check': return route.fulfill(json=admin)
                if not admin: return route.fulfill(status=403, json={"message": "Not allowed"})
                if name == 'admin_reports': return route.fulfill(json=REPORTS)
                return route.fulfill(json=None)
            return handle(route)
        pg.route(SB + '/**', hh); pg.route(re.compile(r'https://(fonts|tiles)\..*'), lambda r: r.abort())
        pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
        pg.goto('http://localhost:8765/index.html#settings'); pg.wait_for_timeout(3500)
        res['row'] = pg.query_selector('a[href="#settings-reports"]') is not None
        res['row_text'] = pg.inner_text('a[href="#settings-reports"]') if res['row'] else None
        pg.evaluate("location.hash='#settings-reports'"); pg.wait_for_timeout(1200)
        res['cards'] = len(pg.query_selector_all('.rpt'))
        res['not_available'] = 'isn’t available' in pg.inner_text('#app')
        if admin and res['cards']:
            res['no_injected_tags'] = pg.evaluate("!document.querySelector('.rpt img,.rpt script,.rpt p b b')")
            res['text_shown'] = 'Troll<script>' in pg.inner_text('.rpt') and '<img src=x onerror=alert(1)> hey' in pg.evaluate("document.querySelector('.rctx').textContent")
            pg.click('[data-a=rrem]'); pg.wait_for_timeout(300)
            res['first_tap_arms'] = 'Tap again' in pg.inner_text('[data-a=rrem]') and not any(c[0] == 'admin_remove_user' for c in calls)
            pg.click('[data-a=rrem]'); pg.wait_for_timeout(600)
            res['second_tap_removes'] = [json.loads(c[1]) for c in calls if c[0] == 'admin_remove_user']
            pg.click('[data-a=rdis]'); pg.wait_for_timeout(600)
            res['dismiss'] = [json.loads(c[1]) for c in calls if c[0] == 'admin_dismiss_report']
        pg.screenshot(path='/tmp/reports_%s.png' % ('admin' if admin else 'user'))
        b.close()
    return res, errs
ra, ea = run(True); ru, eu = run(False)
print(json.dumps({'admin': ra, 'user': ru}, indent=1))
errors = ea + eu
if not (ra['row'] and ra['cards'] == 1 and ra.get('no_injected_tags') and ra.get('text_shown') and ra.get('first_tap_arms')
        and ra.get('second_tap_removes') == [{'p_user': 'u2', 'p_note': 'Report 7'}] and ra.get('dismiss') == [{'p_id': 7}]): errors.append('admin checks failed')
if ru['row'] or ru['cards'] or not ru['not_available']: errors.append('non-owner checks failed')
print('errors:', errors)
