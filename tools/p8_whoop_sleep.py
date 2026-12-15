import pathlib,sys
p=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'index.html');s=p.read_text()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
# 1. check-in: Whoop sleep replaces the manual stepper
rep("""function cCheck(date){
  const c=L(date).check||{},done=Object.keys(c).length>0;""",
"""function whoopSleep(date){const r=(window.HD||[]).find(x=>x.day===date);return r&&r.sleep_hours!=null?r:null}
function cCheck(date){
  const c=L(date).check||{},done=['energy','sore','shoulder'].some(k=>c[k]!=null),ws=whoopSleep(date),hasW=!!(window.HD&&window.HD.length);
  const sleepRow=ws?`<div class="q"><span>Sleep</span><div style="text-align:right"><b class="num" style="font-size:22px">${(+ws.sleep_hours).toFixed(1)} h</b><div class="mute" style="font-size:12px">from Whoop${ws.sleep_perf!=null?' · '+Math.round(ws.sleep_perf)+'% of what you needed':''}</div></div></div>`
    :`<div class="q"><span>Sleep${hasW&&date===today()?'<small class="mute" style="display:block;font-size:12px;font-weight:500">Whoop hasn’t scored last night yet</small>':''}</span><div class="row" style="flex-wrap:nowrap"><button class="icon-btn" data-a="sleep" data-v="-0.5" aria-label="Less sleep">−</button><b class="num" style="font-size:22px;min-width:64px;text-align:center">${c.sleep!=null?esc(c.sleep)+' h':'–'}</b><button class="icon-btn" data-a="sleep" data-v="0.5" aria-label="More sleep">+</button></div></div>`;""")
rep("""  <div class="q"><span>Sleep</span><div class="row" style="flex-wrap:nowrap"><button class="icon-btn" data-a="sleep" data-v="-0.5" aria-label="Less sleep">−</button><b class="num" style="font-size:22px;min-width:64px;text-align:center">${c.sleep!=null?esc(c.sleep)+' h':'–'}</b><button class="icon-btn" data-a="sleep" data-v="0.5" aria-label="More sleep">+</button></div></div>
  ${seg('energy'""","""  ${sleepRow}
  ${seg('energy'""")
# 2. copy Whoop sleep into today's log (check-in + 7h habit) so streaks, XP and Claude see it
rep("if(!r.error){HD=r.data||[];hdAt=Date.now();if(S.view==='today')safeRender()}",
    "if(!r.error){HD=r.data||[];hdAt=Date.now();applyWhoopSleep();if(S.view==='today')safeRender()}")
rep("window.loadHealth=loadHealth;","""window.loadHealth=loadHealth;
function applyWhoopSleep(){
  if(!S.logsReady)return setTimeout(applyWhoopSleep,1500);
  [today(),addD(today(),-1)].forEach(d=>{const w=whoopSleep(d);if(!w)return;const v=+(+w.sleep_hours).toFixed(1),l=M(d);let ch=false;
    l.check=l.check||{};if(l.check.sleep!==v){l.check.sleep=v;l.check.sleepSrc='whoop';ch=true}
    if(v>=7&&(S.cfg&&(S.cfg.habits||[]).some(h=>h.id==='sleep'))){l.habits=l.habits||{};if(!l.habits.sleep){l.habits.sleep=true;ch=true}}
    if(ch)touch(d)})}""")
p.write_text(s);print('ok')
