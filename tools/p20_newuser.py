p='src/rs.js';s=open(p).read()
def rep(s,o,n):
    assert s.count(o)==1,(s.count(o),o[:80]);return s.replace(o,n)
s=rep(s,"#rsAuth .msg{min-height:20px;font-size:14px;text-align:center;color:#66665f}",
"#rsAuth .msg{min-height:20px;font-size:14px;text-align:center;color:#66665f;background:none;border:0;padding:0;max-width:none;align-self:auto;border-radius:0}")
s=rep(s,"await authScreen(iv?'up':'in')}","let seen=null;try{seen=localStorage.getItem('rs_seen')}catch(e){}await authScreen(iv||!seen?'up':'in')}")
s=rep(s,"if(data.session){user=data.session.user;el.remove();resolve(user)}","if(data.session){try{localStorage.setItem('rs_seen','1')}catch(e){}user=data.session.user;el.remove();resolve(user)}")
s=rep(s,"    else if(data.session)user=data.session.user;","    else if(data.session){user=data.session.user;try{localStorage.setItem('rs_seen','1')}catch(e){}}")
open(p,'w').write(s)

p='index.html';s=open(p).read()
s=rep(s,"""  if(S.cfgState==='none')return'<div class="card"><h3>Welcome to Runset</h3><p class="mute" style="margin:6px 0 14px">Build your week: gym sessions, runs and any sports you play. Or ask your Claude to write a plan for you through the Runset connector.</p><a class="btn full" href="#build">Build my program</a></div>';""",
"""  if(S.cfgState==='none')return'<div class="card welcome"><h3>Welcome to Runset 👋</h3><p class="mute" style="margin:6px 0 14px">Answer a few quick questions and your AI coach builds your week: gym sessions, runs and the sports you already play. It takes about 2 minutes.</p><a class="btn acc full" href="#intake">Build my plan with the coach</a><a class="btn ghost full" href="#build" style="margin-top:8px">I’ll build it myself</a></div>';""")
# first-session tip inside an open gym session
s=rep(s,"  h+=focusBlk(sess);\n  h+=`<details><summary>Warm-up · 8 min</summary>",
"""  let tipOff=false;try{tipOff=!!localStorage.getItem('runset.tipRir')}catch(e){}
  if(!tipOff&&!(S.o&&S.o.n&&S.o.n.gym))h+=`<div class="tip"><b>First session?</b> “Leave ${weekCfg(w,date).rir} reps in reserve” means stop each set while you could still do about ${weekCfg(w,date).rir} more clean reps. Pick a weight that feels like that; the app remembers it for next time. Tap <b>How to</b> on any exercise for a video.<button class="btn ghost sm" data-tip="rir">Got it</button></div>`;
  h+=focusBlk(sess);
  h+=`<details><summary>Warm-up · 8 min</summary>""")
s=rep(s,"/* ---------- how-to videos ---------- */",
"""document.addEventListener('click',e=>{const b=e.target.closest('[data-tip]');if(!b)return;try{localStorage.setItem('runset.tipRir','1')}catch(x){}const t=b.closest('.tip');if(t)t.remove()});
/* ---------- how-to videos ---------- */""")
css=""".tip{margin:12px 0;padding:12px 14px;border-radius:16px;background:rgba(214,255,90,.28);border:1px solid rgba(160,200,30,.35);font-size:14px;line-height:1.45}.tip .btn{display:block;margin-top:10px}
"""
i=s.index('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
