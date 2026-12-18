p='index.html';s=open(p).read()
def rep(o,n,cnt=1):
    global s
    assert s.count(o)==cnt,(s.count(o),o[:90]); s=s.replace(o,n)
helper=r'''/* ---------- fixing a missed session after the day ----------
   Up to the end of the next day you can cancel or move a missed session (one late fix a week).
   Sessions put there by a plan change (not your usual days, not added by you) can always be fixed.
   Older days lock; a streak freeze covers a missed day automatically if you have one. */
function lateFix(date,k){const t=today();if(date>=t)return{ok:true};
  const c=S.cfg||{},d=pd(date).getDay(),ov=(c.overrides||{})[date]||{},uo=dayOv(date);
  const base=k==='run'?(c.runDays||[]).includes(d):k==='gym'?!!(c.gymDays&&c.gymDays[d]):(sportOf(k).days||[]).includes(d);
  if(!base&&uo[k]!==true&&!(uo.fr&&uo.fr[k])&&ov[k])return{ok:true,free:true};
  const fz=SS.bank&&SS.bank.available?` You have ${SS.bank.available} streak freeze${SS.bank.available===1?'':'s'}, and one covers a missed day automatically.`:' A streak freeze would cover it automatically; you earn one by finishing every session in a week.';
  if(date<addD(t,-1))return{ok:false,why:'Past days lock after a day, so this one can’t be changed.'+fz};
  if(lateUsed())return{ok:false,why:'You’ve already fixed a past day this week (one a week).'+fz};
  return{ok:true,late:true}}
const lateUsed=()=>((S.set&&S.set.lateCx)||[]).some(x=>x.at>=weekStartOf(today()));
function noteLate(date,k){const f=lateFix(date,k);if(!f.late)return;const a=((S.set&&S.set.lateCx)||[]).filter(x=>x.at>=addD(today(),-60));a.push({d:date,k,at:today()});S.set={...S.set,lateCx:a};saveSet()}
'''
rep("function weekStartOf(d){",helper+"function weekStartOf(d){")
# sport card buttons
o="""  ${x.done?'':`<div class="row" style="margin-top:8px;flex-wrap:nowrap"><button class="btn ghost sm" style="flex:1" data-a="scancel" data-s="${esc(id)}" data-d="${date}">Cancelled</button><label class="btn ghost sm tmove" style="flex:1">Move day<input type="date" data-smove="${date}" data-s="${esc(id)}" min="${today()}" aria-label="Move ${nm} to another day"></label></div>`}"""
n="""  ${x.done?'':(()=>{const lf=lateFix(date,id);if(!lf.ok)return`<p class="mute" style="font-size:13px;margin-top:8px">${esc(lf.why)}</p>`;return`<div class="row" style="margin-top:8px;flex-wrap:nowrap"><button class="btn ghost sm" style="flex:1" data-a="scancel" data-s="${esc(id)}" data-d="${date}">Cancelled</button><label class="btn ghost sm tmove" style="flex:1">Move day<input type="date" data-smove="${date}" data-s="${esc(id)}" min="${today()}" aria-label="Move ${nm} to another day"></label></div>${lf.late?'<p class="mute" style="font-size:13px;margin-top:6px">Missed it? You can fix one past day a week, until the end of the next day.</p>':lf.free?'<p class="mute" style="font-size:13px;margin-top:6px">A plan change put this here, so fixing it never costs your streak.</p>':''}`})()}"""
rep(o,n)
# record late fixes
rep("if(a==='scancel'){const id=b.dataset.s;","if(a==='scancel'){const id=b.dataset.s;if(!lateFix(b.dataset.d,id).ok)return;noteLate(b.dataset.d,id);")
rep("if(t.dataset.smove){const from=t.dataset.smove,id=t.dataset.s,to=t.value;if(!to||to===from)return;",
    "if(t.dataset.smove){const from=t.dataset.smove,id=t.dataset.s,to=t.value;if(!to||to===from)return;if(!lateFix(from,id).ok)return;noteLate(from,id);")
open(p,'w').write(s);print('ok')
