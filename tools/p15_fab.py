import re
p='index.html'; s=open(p).read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:60],s.count(old)); s=s.replace(old,new)

# 1. CSS: tab bar leaves room on the right; coach bubble sits in that spot (same row, so it never covers content)
rep("nav.tabs{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(10px + env(safe-area-inset-bottom));width:min(calc(100% - 24px),470px);",
    "nav.tabs{position:fixed;left:max(12px,calc(50% - 235px));bottom:calc(10px + env(safe-area-inset-bottom));width:calc(min(100% - 24px,470px) - 62px);")
rep("body.inchat nav.tabs{display:none}",
"""body.inchat nav.tabs{display:none}
#coachfab{position:fixed;z-index:6;bottom:calc(16px + env(safe-area-inset-bottom));left:calc(max(12px,50% - 235px) + min(100% - 24px,470px) - 52px);width:52px;height:52px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:26px;line-height:1;text-decoration:none;background:rgba(255,255,255,.62);-webkit-backdrop-filter:blur(30px) saturate(2);backdrop-filter:blur(30px) saturate(2);border:1px solid rgba(255,255,255,.9);box-shadow:inset 0 1px 0 #fff,0 16px 36px -12px rgba(0,0,0,.3);transition:transform .25s var(--spring)}
#coachfab:active{transform:scale(.93)}#coachfab[hidden]{display:none}
#coachfab.new{background:rgba(200,238,39,.7);animation:fabpop .6s var(--spring)}
#coachfab .nb{position:absolute;top:-4px;right:-4px;min-width:20px;height:20px;padding:0 5px;border-radius:99px;background:var(--orange);color:#fff;font:800 12px/20px system-ui,sans-serif;text-align:center;box-shadow:0 0 0 2px #fff}
@keyframes fabpop{0%{transform:scale(.6)}100%{transform:scale(1)}}
@media (max-width:380px){nav.tabs a{font-size:10px}}
.feed{margin:12px 0}.feed>summary{font-weight:700;cursor:pointer;padding:6px 2px}.feed .nw{background:var(--orange);color:#fff;border-radius:99px;padding:1px 8px;font-size:12px;margin-left:6px}""")

# 2. the bubble itself
rep('</nav>\n\n<script>','</nav>\n<a id="coachfab" href="#coach" aria-label="Your AI coach" hidden>🐾<b class="nb" hidden></b></a>\n\n<script>')

# 3. render hook
rep("function render(){","function render(){fabUpdate();")

# 4. unread logic: only mark as seen when the coach screen is opened
old="if(!r.error){CO.rows=r.data||[];safeRender();const un=CO.rows.filter(x=>!x.seen_at).map(x=>x.id);if(un.length)sb.from('coach_decisions').update({seen_at:new Date().toISOString()}).in('id',un).then(()=>{})}}catch(e){}}"
new="if(!r.error){const keep=new Set((CO.rows||[]).filter(x=>x._new).map(x=>x.id));CO.rows=(r.data||[]).map(x=>keep.has(x.id)?{...x,_new:true}:x);safeRender()}}catch(e){}}\n"\
"const coachUnread=()=>(CO.rows||[]).filter(x=>!x.seen_at&&!x.undone_at).length;\n"\
"function markCoachSeen(){const sb=sbx(),un=(CO.rows||[]).filter(x=>!x.seen_at);if(!un.length||!sb)return;const t=new Date().toISOString();un.forEach(x=>{x.seen_at=t;x._new=true});sb.from('coach_decisions').update({seen_at:t}).in('id',un.map(x=>x.id)).then(()=>{});fabUpdate()}\n"\
"function fabUpdate(){const f=document.getElementById('coachfab');if(!f)return;\n"\
"  const show=!!myId()&&!['coach','intake','chat'].includes(S.view);f.hidden=!show;if(!show)return;\n"\
"  if(aiOn()&&CO.rows===null)loadCoach(false);\n"\
"  const n=aiOn()?coachUnread():0,b=f.querySelector('.nb');b.hidden=!n;b.textContent=n>9?'9+':String(n);\n"\
"  const was=f.classList.contains('new');f.classList.toggle('new',n>0);f.setAttribute('aria-label',n?'Your AI coach, '+n+' new':'Your AI coach');if(n&&!was){f.style.animation='none';void f.offsetWidth;f.style.animation=''}}\n"\
"setInterval(()=>{if(!document.hidden&&aiOn()&&myId())loadCoach(true)},120000);\n"\
"document.addEventListener('visibilitychange',()=>{if(!document.hidden&&aiOn()&&myId())loadCoach(true)});"
rep(old,new)

# 5. move the decision cards into a reusable function and show them at the top of the coach screen
a=s.index("${rows.map(d=>`<div class=\"cd\">")
b=s.index("`).join('')}${acts}</div>`}",a)
inner=s[a+2:b+len("`).join('')")]   # rows.map(...).join('')
s=s[:a]+"${coachRows(rows)}"+s[b+len("`).join('')}"):]
rep("function coachHTML0(){","const coachRows=rows=>"+inner+"\nfunction coachHTML0(){")
rep("function vCoach(){\n","function vCoach(){\n  const fresh=(CO.rows||[]).filter(x=>!x.seen_at).length;markCoachSeen();\n  const feedRows=(CO.rows||[]).slice(0,3),newN=feedRows.filter(x=>x._new).length;\n  const feed=aiOn()&&feedRows.length?`<details class=\"feed\" ${newN?'open':''}><summary>From your coach${newN?`<span class=\"nw\">${newN} new</span>`:''}</summary><div class=\"card coachc\">${coachRows(feedRows)}</div></details>`:'';\n")
rep('<small>Knows your plan, sessions and recovery</small></div></header>\n  <div class="msgs" id="aimsgs"></div>','<small>Knows your plan, sessions and recovery</small></div></header>\n  ${feed}<div class="msgs" id="aimsgs"></div>')
open(p,'w').write(s)
print('ok')
