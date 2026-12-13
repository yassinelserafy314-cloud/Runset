"""Patch 1: sports each person defines, replacing built-in tennis."""
import pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
s = P.read_text()

def sw(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit(f'{c} matches (want {n}) for: {old[:90]!r}')
    s = s.replace(old, new)

# CSS: a generic sport colour, plus emoji icons
sw('.k-tennis{background:var(--lime);color:#111}', '.k-tennis,.k-sport{background:var(--lime);color:#111}.kic .emo{font-size:17px;line-height:1}')
sw('.d-tennis{background:var(--lime);box-shadow:inset 0 0 0 1.5px #86a10f}', '.d-tennis,.d-sport{background:var(--lime);box-shadow:inset 0 0 0 1.5px #86a10f}')

sw("['agi','Agility','Tennis']", "['agi','Agility','Sports']")

# helpers
sw("const tennisDays=()=>(S.set&&S.set.tennisDays)||S.cfg.tennisDays||[];",
"""const CORE=['run','gym','task'];
const NONSP=['gym','run','desk','tasks','check','habits','water','date','times'];
function sports(){const c=S.cfg;if(!c)return[];if(Array.isArray(c.sports))return c.sports;
  const d=(S.set&&S.set.tennisDays)||c.tennisDays;return d&&d.length?[{id:'tennis',name:'Tennis',emoji:'🎾',days:d,time:toHM((c.times||{}).tennis)||'07:00',min:90}]:[]}
const sportOf=id=>sports().find(x=>x.id===id)||{id,name:id==='tennis'?'Tennis':'Sport',emoji:id==='tennis'?'🎾':'🏅',days:[],min:60};
const isSp=k=>!CORE.includes(k);
const kcls=k=>CORE.includes(k)||k==='tennis'?k:'sport';
const mvOf=(uo,id)=>(uo.mv||{})[id]||(id==='tennis'?uo.moved:null)||null;
const frOf=(uo,id)=>(uo.fr||{})[id]||(id==='tennis'?uo.from:null)||null;""")

sw("function baseT(k){const raw=((S.cfg&&S.cfg.times)||{})[k]||''",
   "function baseT(k){const sp=isSp(k)&&sports().find(x=>x.id===k),raw=sp?(sp.time||''):((S.cfg&&S.cfg.times)||{})[k]||''")

sw("function weeklyTennis(date){const c=S.cfg,ov=(c.overrides||{})[date]||{};return'tennis' in ov?!!ov.tennis:tennisDays().includes(pd(date).getDay())}\n", "")

# plan(): every sport
sw("  const ten='tennis' in uo?uo.tennis:'tennis' in ov?ov.tennis:tennisDays().includes(d);\n", "")
sw("  if(ten)it.push({k:'tennis'});\n",
   "  sports().forEach(x=>{const on=x.id in uo?uo[x.id]:x.id in ov?ov[x.id]:(x.days||[]).includes(d);if(on)it.push({k:x.id})});\n")

# scoring
sw("n:{gym:0,run:0,tennis:0,desk:0,early:0,sleep:0}", "n:{gym:0,run:0,sport:0,desk:0,early:0,sleep:0}")
sw("    if(l.tennis&&l.tennis.done){add('agi',80);out.n.tennis++}",
   "    for(const k in l)if(!NONSP.includes(k)&&l[k]&&l[k].done){add('agi',80);out.n.sport++}")
sw("W={w,start,planned:0,done:0,gym:0,run:0,tennis:0,gymP:0,runP:0,tennisP:0,desk:0,check:0,habit:0}",
   "W={w,start,planned:0,done:0,gym:0,run:0,sport:0,gymP:0,runP:0,sportP:0,desk:0,check:0,habit:0}")
sw("main(plan(d)).forEach(p=>{W.planned++;W[p.k+'P']++;if(isDone(l,p.k)){W.done++;W[p.k]++}});",
   "main(plan(d)).forEach(p=>{const kk=isSp(p.k)?'sport':p.k;W.planned++;W[kk+'P']++;if(isDone(l,p.k)){W.done++;W[kk]++}});")
sw("  {n:'Every tennis session',v:W.tennis,t:W.tennisP},",
   "  {n:sports().length===1?'Every '+sports()[0].name.toLowerCase()+' session':'Every sports session',v:W.sport,t:W.sportP},")
sw("t:o=>o.n.gym+o.n.run+o.n.tennis>0", "t:o=>o.n.gym+o.n.run+o.n.sport>0")
sw("${o.n.gym+o.n.run+o.n.tennis}", "${o.n.gym+o.n.run+o.n.sport}")
sw("['gym','run','tennis'].forEach(k=>isDone(l,k)&&n++);", "Object.keys(l).forEach(k=>k!=='desk'&&!['tasks','check','habits','water','date','times'].includes(k)&&isDone(l,k)&&n++);")

# icon row
sw("const kr=(k,t,next)=>`<div class=\"kr\"><span class=\"kic k-${k}\">${ICON[k]}</span>",
   "const kr=(k,t,next)=>`<div class=\"kr\"><span class=\"kic k-${kcls(k)}\">${ICON[k]||'<span class=\"emo\">'+esc(sportOf(k).emoji||'🏅')+'</span>'}</span>")

# today
sw("p.k==='task'?cTask(date,p.t):cTennis(date)});", "p.k==='task'?cTask(date,p.t):cSport(date,p.k)});")
old_off = s[s.index("  const uo=dayOv(date);if(uo.tennis===false&&!before)"):]
old_off = old_off[:old_off.index("\n")+1]
sw(old_off, """  const uo=dayOv(date);if(!before)sports().forEach(x=>{if(uo[x.id]!==false)return;const mv=mvOf(uo,x.id);
    h+=`<div class="card item off">${kr(x.id,'<span class="time">'+(mv?'Moved to '+esc(shortDay(mv)):'Cancelled')+'</span>')}<div class="head"><div><h3>No ${esc(x.name.toLowerCase())} today</h3><div class="mute">${mv?'Your session is on '+esc(shortDay(mv))+' instead.':'Doesn’t count against your week or streak.'}</div></div><button class="btn ghost sm" data-a="sundo" data-s="${esc(x.id)}" data-d="${date}">Undo</button></div></div>`});
""")

start = s.index("function cTennis(date){")
end = s.index("function cTask(date,t)")
s = s[:start] + r"""function cSport(date,id){
  const sp=sportOf(id),l=L(date),x=l[id]||{},open=S.open[date+id],nx=S.nextK===id,nm=esc(sp.name),dm=sp.min||60,fr=frOf(dayOv(date),id);
  if(x.done&&!open)return`<div class="card item done">${kr(id,tLabel(id,date))}<div class="head"><div><h3>${nm}</h3><div class="mute">${esc(x.min||dm)} min${x.rating?' · felt '+esc(x.rating)+'/5':''}${x.focus?' · '+esc(x.focus):''}</div></div><button class="btn ghost sm" data-a="open" data-k="${esc(id)}">Edit</button></div></div>`;
  return`<div class="card item ${nx?'next':''}">${kr(id,tLabel(id,date),nx)}<h3>${nm}</h3>${sp.place?`<p class="mute" style="margin-top:2px">${esc(sp.place)}</p>`:''}
  <div class="q"><span>Minutes</span><input inputmode="numeric" data-in="${esc(id)}.min" value="${esc(x.min??dm)}"></div>
  <div class="q"><span>How it went</span><div class="seg">${[1,2,3,4,5].map(v=>`<button class="${x.rating==v?'on':''}" data-a="seg" data-f="${esc(id)}.rating" data-v="${v}">${v}</button>`).join('')}</div></div>
  <div class="q"><span>Worked on</span><input data-in="${esc(id)}.focus" value="${esc(x.focus??'')}" placeholder="What you practised"></div>
  <button class="btn full" data-a="done" data-k="${esc(id)}">${x.done?'Save changes':'Mark '+esc(sp.name.toLowerCase())+' done'}</button>
  ${x.done?'':`<div class="row" style="margin-top:8px;flex-wrap:nowrap"><button class="btn ghost sm" style="flex:1" data-a="scancel" data-s="${esc(id)}" data-d="${date}">Cancelled</button><label class="btn ghost sm tmove" style="flex:1">Move day<input type="date" data-smove="${date}" data-s="${esc(id)}" min="${today()}" aria-label="Move ${nm} to another day"></label></div>`}${fr?`<p class="mute" style="font-size:13px;margin-top:8px">Moved here from ${esc(shortDay(fr))}. <button class="lnk" data-a="sundo" data-s="${esc(id)}" data-d="${date}">Undo</button></p>`:''}</div>`;
}
""" + s[end:]

# plan view
sw("  if(p.k==='tennis')return'Tennis';return p.t.title}", "  if(p.k==='task')return p.t.title;return sportOf(p.k).name}")
sw("<span class=\"dots\">${it.map(p=>`<i class=\"d-${p.k}\"></i>`).join('')}</span>", "<span class=\"dots\">${it.map(p=>`<i class=\"d-${kcls(p.k)}\"></i>`).join('')}</span>")
sw("<span><i class=\"d-tennis\"></i>Tennis</span>", "${sports().length?`<span><i class=\"d-sport\"></i>${sports().length===1?esc(sports()[0].name):'Sports'}</span>`:''}")
a = s.index("  if(inB){const uo2=dayOv(sel),hasT=")
b = s.index("    h+=`<button class=\"btn full\" data-a=\"goto\" data-d=\"${sel}\">Open this day</button>`}")
s = s[:a] + r"""  if(inB){const uo2=dayOv(sel);
    sports().forEach(x=>{const has=it.some(p=>p.k===x.id),dn=isDone(l,x.id),nm=esc(x.name),nl=esc(x.name.toLowerCase());
      if(!past||sel===today()){if(has&&!dn)h+=`<div class="row" style="margin-top:12px;flex-wrap:nowrap"><button class="btn ghost sm" style="flex:1" data-a="scancel" data-s="${esc(x.id)}" data-d="${sel}">Cancel ${nl}</button><label class="btn ghost sm tmove" style="flex:1">Move ${nl}<input type="date" data-smove="${sel}" data-s="${esc(x.id)}" min="${today()}" aria-label="Move ${nm} to another day"></label></div>`;
        else if(!has)h+=`<button class="btn ghost sm full" style="margin-top:8px" data-a="sadd" data-s="${esc(x.id)}" data-d="${sel}">${esc(x.emoji||'')} Add ${nl} this day</button>`}
      if(x.id in uo2){const mv=mvOf(uo2,x.id),fr=frOf(uo2,x.id);h+=`<p class="mute" style="font-size:13px;margin-top:8px">${uo2[x.id]?(fr?nm+' moved here from '+esc(shortDay(fr))+'.':'Extra '+nl+' session added.'):(mv?nm+' moved to '+esc(shortDay(mv))+'.':nm+' cancelled.')} <button class="lnk" data-a="sundo" data-s="${esc(x.id)}" data-d="${sel}">Undo</button></p>`}});
""" + s[b:]
sw("p.k==='run'?'Run':'Tennis'}</span>", "p.k==='run'?'Run':esc(sportOf(p.k).name)}</span>")

# settings: sports times and sports card
sw("${[['run','Run'],['gym','Gym'],['tennis','Tennis']].map(([k,n])=>", "${[['run','Run'],['gym','Gym'],...sports().map(x=>[x.id,x.name])].map(([k,n])=>")
a = s.index("  h+=`<div class=\"sec\"><h2>Tennis days</h2></div>")
b = s.index("\n", a)
s = s[:a] + "  h+=`<div class=\"sec\"><h2>Sports</h2><a href=\"#build\">Edit</a></div><div class=\"card\">${sports().length?sports().map(x=>`<div class=\"srow\"><div><b>${esc((x.emoji||'')+' '+x.name)}</b><small>${(x.days||[]).length?(x.days||[]).map(i=>DOW[i].slice(0,3)).join(', '):'No usual days'}</small></div></div>`).join(''):'<p class=\"mute\">No sports yet.</p>'}<a class=\"btn ghost sm full\" style=\"margin-top:10px\" href=\"#build\">Add or edit sports</a></div>`;" + s[b:]

# events
a = s.index("  if(t.dataset.tmove){")
b = s.index("  if(t.dataset.pf){")
s = s[:a] + r"""  if(t.dataset.smove){const from=t.dataset.smove,id=t.dataset.s,to=t.value;if(!to||to===from)return;moveSport(id,from,to);
    toast(sportOf(id).name+' moved to '+shortDay(to));t.blur();S.need=false;render();return}
""" + s[b:]
sw("    if(k==='tennis'&&l.tennis.min==null)l.tennis.min=90;", "    if(isSp(k)&&l[k].min==null)l[k].min=sportOf(k).min||60;")
a = s.index("  if(a==='tday'){")
b = s.index("  if(a==='equip'){")
s = s[:a] + s[b:]
a = s.index("  if(a==='tcancel'){")
b = s.index("  if(a==='breed'){")
s = s[:a] + r"""  if(a==='scancel'){const id=b.dataset.s;setDayOv(b.dataset.d,{[id]:false});toast(sportOf(id).name+' cancelled · streak safe');render();return}
  if(a==='sadd'){const id=b.dataset.s;setDayOv(b.dataset.d,{[id]:true});toast(sportOf(id).name+' added · '+shortDay(b.dataset.d));render();return}
  if(a==='sundo'){undoSport(b.dataset.s,b.dataset.d);toast('Back to the usual plan');render();return}
""" + s[b:]
sw("'task','water','tday','feel'", "'task','water','feel'")

# day-override helpers for moves
sw("function shortDay(d){", r"""function ovPatch(date,id,on,key,val){const uo=dayOv(date),m={...(uo[key]||{})};if(val==null)delete m[id];else m[id]=val;
  const p={[id]:on,[key]:Object.keys(m).length?m:null};if(id==='tennis'){if(key==='mv')p.moved=null;if(key==='fr')p.from=null}return p}
function moveSport(id,from,to){const orig=frOf(dayOv(from),id);
  if(orig){setDayOv(from,ovPatch(from,id,null,'fr',null));setDayOv(orig,ovPatch(orig,id,false,'mv',to));setDayOv(to,ovPatch(to,id,true,'fr',orig))}
  else{setDayOv(from,ovPatch(from,id,false,'mv',to));setDayOv(to,ovPatch(to,id,true,'fr',from))}}
function undoSport(id,d){const uo=dayOv(d),mv=mvOf(uo,id),fr=frOf(uo,id);
  if(mv)setDayOv(mv,ovPatch(mv,id,null,'fr',null));if(fr)setDayOv(fr,ovPatch(fr,id,null,'mv',null));
  const p=ovPatch(d,id,null,'mv',null);const q=ovPatch(d,id,null,'fr',null);setDayOv(d,{...p,fr:q.fr,...(id==='tennis'?{from:null}:{})})}
function shortDay(d){""")

P.write_text(s)
left = [l for l in s.split('\n') if 'tennis' in l.lower()]
print('ok; remaining tennis lines:', len(left))
for l in left: print('  ', l.strip()[:160])
