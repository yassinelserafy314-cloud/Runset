/* ---------- builder: everyone edits their own program ---------- */
const LIM={sets:[1,12],reps:[1,100],rest:[0,600],warm:[0,1800],run:[5,14400],walk:[0,1800],rpt:[1,50],min:[1,240],smin:[5,600],weeks:[1,24],rir:[0,5]};
const clamp=(k,v)=>{const r=LIM[k];if(!r||isNaN(v))return v;return Math.min(r[1],Math.max(r[0],v))};
const MUS=[['chest','Chest'],['shoulders','Front shoulders'],['reardelts','Rear shoulders'],['triceps','Triceps'],['biceps','Biceps'],['forearms','Forearms'],['lats','Lats'],['upperback','Upper back'],['lowerback','Lower back'],['core','Core'],['obliques','Obliques'],['glutes','Glutes'],['quads','Quads'],['hamstrings','Hamstrings'],['calves','Calves']];
const LIB=[
 ['Back squat','quads,glutes,core','kg,reps','8',120],['Goblet squat','quads,glutes,core','kg,reps','10',90],['Leg press','quads,glutes','kg,reps','10',90],
 ['Bulgarian split squat','quads,glutes','kg,reps','8 each leg',90],['Walking lunge','quads,glutes','kg,reps','10 each leg',75],['Deadlift','hamstrings,glutes,lowerback,upperback','kg,reps','5',150],
 ['Romanian deadlift','hamstrings,glutes,lowerback','kg,reps','8',120],['Hip thrust','glutes,hamstrings','kg,reps','10',90],['Leg curl','hamstrings','kg,reps','12',60],
 ['Leg extension','quads','kg,reps','12',60],['Calf raise','calves','kg,reps','15',45],['Bench press','chest,triceps,shoulders','kg,reps','8',120],
 ['Dumbbell bench press','chest,triceps,shoulders','kg,reps','10',90],['Incline dumbbell press','chest,shoulders,triceps','kg,reps','10',90],['Push-ups','chest,triceps,shoulders,core','reps','max minus 2',75],
 ['Dips','chest,triceps','reps','8',90],['Overhead press','shoulders,triceps,core','kg,reps','8',120],['Dumbbell shoulder press','shoulders,triceps','kg,reps','10',90],
 ['Lateral raise','shoulders','kg,reps','15',45],['Rear delt fly','reardelts,upperback','kg,reps','15',45],['Face pull','reardelts,upperback','kg,reps','15',60],
 ['Pull-ups','lats,upperback,biceps','reps','max minus 2',120],['Lat pulldown','lats,upperback,biceps','kg,reps','10',90],['Seated cable row','upperback,lats,biceps','kg,reps','10',90],
 ['One-arm dumbbell row','lats,upperback,biceps','kg,reps','10 each side',75],['Barbell row','upperback,lats,lowerback','kg,reps','8',120],['Bicep curl','biceps,forearms','kg,reps','12',45],
 ['Hammer curl','biceps,forearms','kg,reps','12',45],['Triceps pushdown','triceps','kg,reps','12',45],['Overhead triceps extension','triceps','kg,reps','12',45],
 ['Plank','core','sec','45 sec',45],['Side plank','obliques,core','sec','30 sec each side',30],['Dead bug','core','reps','10 each side',45],
 ['Hanging knee raise','core','reps','12',60],['Russian twist','obliques,core','reps','20',45],['Kettlebell swing','glutes,hamstrings,lowerback,core','kg,reps','15',60],
 ['Farmer carry','forearms,upperback,core','kg,sec','40 sec',60],['Box jump','quads,glutes,calves','reps','5',90],['Burpees','quads,chest,core','reps','10',60]
].map(([name,m,f,target,rest])=>({id:'lib-'+name.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/-$/,''),name,muscles:m.split(','),fields:f.split(','),target,rest,sets:3,targets:m.split(',').map(k=>(MUS.find(x=>x[0]===k)||[,k])[1]).slice(0,3).join(', ')}));

const RESERVED=['run','gym','task','tasks','times','check','habits','water','date','desk','sports','mv','fr','moved','from'];
const slug=t=>String(t||'').toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,24);
const uid=p=>p+Math.random().toString(36).slice(2,7);
const clone=o=>JSON.parse(JSON.stringify(o));

function blankProgram(){return{block:1,start:today(),coach:'',sessions:{},gymDays:{},runDays:[],runs:[{reps:6,run:60,walk:90,warm:300}],weeks:[{rir:3,note:''},{rir:3,note:''},{rir:2,note:''},{rir:3,deload:true,note:'Lighter week.'}],sports:[],habits:[{id:'water',name:'Water goal'},{id:'sleep',name:'7+ h sleep'}],desk:[],warmup:[],overrides:{}}}
function bdStart(){
  const c=S.cfg&&Object.keys(S.cfg).length?clone(S.cfg):blankProgram();
  c.sessions=c.sessions||{};c.gymDays=c.gymDays||{};c.runDays=c.runDays||[];c.runs=c.runs&&c.runs.length?c.runs:[{reps:6,run:60,walk:90,warm:300}];
  c.weeks=c.weeks&&c.weeks.length?c.weeks:blankProgram().weeks;c.habits=c.habits||[];c.desk=c.desk||[];c.overrides=c.overrides||{};
  if(!Array.isArray(c.sports)){const sp=sports();c.sports=clone(sp)}
  S.bd=c;S.bdDirty=false;S.bdOpen=null;S.bdPick=null;
}
function bdMark(){S.bdDirty=true;const b=document.getElementById('bdbar');if(b)b.classList.add('on')}
function allExercises(){const m=new Map();Object.values((S.bd||S.cfg||{}).sessions||{}).forEach(x=>(x.exercises||[]).forEach(e=>{if(!m.has(e.id))m.set(e.id,e)}));((S.bd||{}).custom||[]).forEach(e=>{if(!m.has(e.id))m.set(e.id,e)});LIB.forEach(e=>{if(![...m.values()].some(x=>x.name.toLowerCase()===e.name.toLowerCase()))m.set(e.id,e)});return[...m.values()]}
function estMin(sess){let s=480;(sess.exercises||[]).forEach(e=>{s+=(e.sets||3)*(40+(+e.rest||60))});return Math.round(s/60)}
function runTotal(r){return r.steady?Math.round((r.warm||0)/60+(+r.min||0)):Math.round(((r.warm||0)+(r.reps||0)*((r.run||0)+(r.walk||0)))/60)}

const nIn=(path,val,lim,lab,unit)=>`<label class="bin"><span>${lab}</span><span class="bif"><input inputmode="numeric" data-bp="${path}" data-lim="${lim||''}" value="${esc(val??'')}">${unit?`<i>${unit}</i>`:''}</span></label>`;
const tIn=(path,val,lab,ph,max,narrow)=>`<label class="bin ${narrow?'':'wide'}"><span>${lab}</span><input data-bp="${path}" data-txt="1" maxlength="${max||60}" value="${esc(val??'')}" placeholder="${esc(ph||'')}"></label>`;

function vBuild(){
  if(!S.bd)bdStart();
  const c=S.bd;
  let h=topbar()+`<div class="ttl"><div class="tr"><h1>Program</h1></div><p>Build and edit your own training. Changes apply when you tap Save.</p></div><div class="save" id="save"></div>`;
  // week pattern
  const sk=Object.keys(c.sessions);
  h+=`<div class="sec"><h2>Your week</h2><em>Usual pattern</em></div><div class="card bweek">`;
  for(let d=0;d<7;d++){const g=c.gymDays[d]||'';
    h+=`<div class="bday"><b>${DOW[d].slice(0,3)}</b><div class="bchips">
      <select data-bx="gday" data-d="${d}" aria-label="Gym on ${DOW[d]}" class="${g?'on':''}"><option value="">No gym</option>${sk.map(k=>`<option value="${esc(k)}" ${g===k?'selected':''}>${esc(c.sessions[k].short||c.sessions[k].name)}</option>`).join('')}</select>
      <button class="chipb ${c.runDays.includes(d)?'on run':''}" data-bx="rday" data-d="${d}">Run</button>
      ${c.sports.map(x=>`<button class="chipb ${(x.days||[]).includes(d)?'on sp':''}" data-bx="sday" data-s="${esc(x.id)}" data-d="${d}" aria-label="${esc(x.name)} on ${DOW[d]}">${esc(x.emoji||'🏅')}</button>`).join('')}
    </div></div>`}
  h+=`<p class="mute" style="font-size:13px;margin-top:8px">One-off changes, like a cancelled session, are made on the day itself in Today or Plan.</p></div>`;
  // gym sessions
  h+=`<div class="sec"><h2>Gym sessions</h2><button class="lnk" data-bx="addsess">+ New session</button></div>`;
  if(!sk.length)h+=`<div class="card"><p class="mute">No gym sessions yet. Tap New session to build one.</p></div>`;
  sk.forEach(k=>{const x=c.sessions[k],open=S.bdOpen===k,est=estMin(x);
    h+=`<div class="card bsess ${open?'open':''}"><button class="bhead" data-bx="opensess" data-k="${esc(k)}"><div><b>${esc(x.name||'Untitled session')}</b><small>${(x.exercises||[]).length} exercises · about ${est} min${est>180?' · over the 3-hour limit':''}</small></div><span class="chev">${open?'−':'+'}</span></button>`;
    if(open){
      h+=`<div class="bgrid">${tIn(`sessions.${k}.name`,x.name,'Name','e.g. Upper body',40)}${tIn(`sessions.${k}.short`,x.short,'Short name','e.g. Upper',14,1)}${tIn(`sessions.${k}.focus`,x.focus,'Focus','What it trains',80)}</div>`;
      (x.exercises||[]).forEach((e,i)=>{const n=x.exercises.length;
        h+=`<div class="bex"><div class="bexh"><b>${i+1}. ${esc(e.name)}</b><div class="bord"><button class="icon-btn sm" data-bx="exup" data-k="${esc(k)}" data-i="${i}" ${i?'':'disabled'} aria-label="Move up">↑</button><button class="icon-btn sm" data-bx="exdn" data-k="${esc(k)}" data-i="${i}" ${i<n-1?'':'disabled'} aria-label="Move down">↓</button><button class="icon-btn sm" data-bx="exdel" data-k="${esc(k)}" data-i="${i}" aria-label="Remove ${esc(e.name)}">×</button></div></div>
        <div class="bgrid">${nIn(`sessions.${k}.exercises.${i}.sets`,e.sets,'sets','Sets')}${tIn(`sessions.${k}.exercises.${i}.target`,e.target,(e.fields||[]).includes('sec')&&!(e.fields||[]).includes('reps')?'Time':'Reps','e.g. 8–10',24,1)}${nIn(`sessions.${k}.exercises.${i}.rest`,e.rest,'rest','Rest','sec')}</div>
        <details class="bmore"><summary>Cue and muscles</summary>${tIn(`sessions.${k}.exercises.${i}.cue`,e.cue,'Cue','How to do it well',160)}<div class="pills sm">${MUS.map(([m,lab])=>`<button class="pill ${(e.muscles||[]).includes(m)?'on':''}" data-bx="exmus" data-k="${esc(k)}" data-i="${i}" data-m="${m}">${lab}</button>`).join('')}</div></details></div>`});
      h+=`<div class="row" style="margin-top:10px;flex-wrap:nowrap"><button class="btn ghost sm" style="flex:1" data-bx="pick" data-k="${esc(k)}">+ Add exercise</button><button class="btn ghost sm" style="flex:1" data-bx="delsess" data-k="${esc(k)}">Delete session</button></div>`;
      if(S.bdPick===k)h+=pickerHTML(k);
    }
    h+='</div>'});
  // runs
  h+=`<div class="sec"><h2>Runs</h2><em>${c.runDays.length?c.runDays.map(d=>DOW[d].slice(0,3)).join(', '):'No run days yet'}</em></div><div class="card">`;
  c.weeks.forEach((w,i)=>{const r=c.runs[Math.min(i,c.runs.length-1)],own=i<c.runs.length,t=runTotal(r);
    h+=`<div class="brun"><div class="bexh"><b>Week ${i+1}</b><div class="seg sm"><button class="${!r.steady?'on':''}" data-bx="rmode" data-i="${i}" data-v="int">Intervals</button><button class="${r.steady?'on':''}" data-bx="rmode" data-i="${i}" data-v="steady">Steady</button></div></div>
    ${own?'':`<p class="mute" style="font-size:13px">Same as week ${c.runs.length}. Edit to change just this week.</p>`}
    <div class="bgrid">${r.steady?nIn(`runs.${i}.min`,r.min,'smin','Run','min')+nIn(`runs.${i}.warmm`,Math.round((r.warm||0)/60),'','Warm-up','min'):nIn(`runs.${i}.reps`,r.reps,'rpt','Repeats')+nIn(`runs.${i}.runm`,+(r.run/60).toFixed(2),'','Run','min')+nIn(`runs.${i}.walkm`,+(r.walk/60).toFixed(2),'','Walk','min')+nIn(`runs.${i}.warmm`,Math.round((r.warm||0)/60),'','Warm-up','min')}</div>
    <small class="mute">About ${t} min in total${t>240?' · over the 4-hour limit':''}</small></div>`});
  h+=`</div>`;
  // weeks
  h+=`<div class="sec"><h2>Block</h2><em>${c.weeks.length} weeks</em></div><div class="card"><div class="bgrid">${nIn('block',c.block,'','Block number')}<label class="bin"><span>Starts</span><input type="date" data-bp="start" data-txt="1" value="${esc(c.start)}"></label></div>
    <div class="srow"><div><b>Weeks in this block</b><small>1 to 24</small></div><div class="step"><button class="icon-btn" data-bx="wk" data-v="-1" aria-label="Fewer weeks">−</button><b class="num">${c.weeks.length}</b><button class="icon-btn" data-bx="wk" data-v="1" aria-label="More weeks">+</button></div></div>
    ${c.weeks.map((w,i)=>`<div class="bwk"><b>Week ${i+1}</b><div class="bgrid">${nIn(`weeks.${i}.rir`,w.rir,'rir','Reps in reserve')}<label class="bin"><span>Lighter week</span><button class="tog ${w.deload?'on':''}" data-bx="deload" data-i="${i}" role="switch" aria-checked="${!!w.deload}" aria-label="Lighter week ${i+1}"></button></label>${tIn(`weeks.${i}.note`,w.note,'Note','Shown on Today',140)}</div></div>`).join('')}</div>`;
  // sports
  h+=`<div class="sec"><h2>Sports</h2><button class="lnk" data-bx="addsport">+ Add sport</button></div>`;
  if(!c.sports.length)h+=`<div class="card"><p class="mute">Add any sport you play: tennis, padel, football, swimming, climbing…</p></div>`;
  c.sports.forEach((x,i)=>{h+=`<div class="card bsport"><div class="bgrid">${tIn(`sports.${i}.emoji`,x.emoji,'Icon','🎾',8,1)}${tIn(`sports.${i}.name`,x.name,'Name','e.g. Padel',24,1)}<label class="bin"><span>Usual time</span><input type="time" data-bp="sports.${i}.time" data-txt="1" value="${esc(x.time||'')}"></label>${nIn(`sports.${i}.min`,x.min,'min','Length','min')}${tIn(`sports.${i}.place`,x.place,'Where / with','e.g. club, with coach',40)}</div>
    <div class="pills sm" style="margin-top:8px">${DOW.map((n,d)=>`<button class="pill ${(x.days||[]).includes(d)?'on':''}" data-bx="sday" data-s="${esc(x.id)}" data-d="${d}">${n.slice(0,3)}</button>`).join('')}</div>
    <button class="lnk" style="margin-top:10px;color:var(--red)" data-bx="delsport" data-i="${i}">Remove ${esc(x.name||'sport')}</button></div>`});
  // habits
  h+=`<div class="sec"><h2>Habits</h2><button class="lnk" data-bx="addhab">+ Add habit</button></div><div class="card">${c.habits.map((x,i)=>`<div class="bgrid" style="align-items:end">${x.id==='water'?`<p class="mute" style="padding:10px 0">Water goal · set in Settings</p>`:tIn(`habits.${i}.name`,x.name,'Habit','e.g. 10k steps',40)}<button class="lnk" style="color:var(--red);padding:12px 0" data-bx="delhab" data-i="${i}">Remove</button></div>`).join('')}</div>`;
  h+=`<div class="sec"><h2>Coach note</h2></div><div class="card">${tIn('coach',c.coach,'Shown at the top of Today','Optional',400)}</div>`;
  h+=`<div style="height:90px"></div><div id="bdbar" class="bdbar ${S.bdDirty?'on':''}"><button class="btn ghost" data-bx="discard">Discard</button><button class="btn" data-bx="savebd">Save program</button></div>`;
  app.innerHTML=h;
}
function pickerHTML(k){const q=(S.bdQ||'').toLowerCase(),have=new Set((S.bd.sessions[k].exercises||[]).map(e=>e.id));
  const list=allExercises().filter(e=>!have.has(e.id)&&(!q||e.name.toLowerCase().includes(q)||(e.targets||'').toLowerCase().includes(q))).slice(0,40);
  return`<div class="bpick"><input id="bdq" data-bx="q" placeholder="Search exercises" value="${esc(S.bdQ||'')}" aria-label="Search exercises">
  <div class="bplist">${list.map(e=>`<button data-bx="addex" data-k="${esc(k)}" data-id="${esc(e.id)}"><b>${esc(e.name)}</b><small>${esc(e.targets||'')}</small></button>`).join('')||'<p class="mute">No match.</p>'}</div>
  <details class="bmore" ${S.bdCustom?'open':''}><summary>Make a custom exercise</summary>
    <div class="bgrid"><label class="bin wide"><span>Name</span><input id="cxn" maxlength="40" placeholder="e.g. Sled push"></label>
    <label class="bin"><span>Track</span><select id="cxf"><option value="kg,reps">Weight + reps</option><option value="reps">Reps only</option><option value="sec">Time</option><option value="kg,sec">Weight + time</option></select></label></div>
    <div class="pills sm" id="cxm">${MUS.map(([m,lab])=>`<button class="pill" data-bx="cxmus" data-m="${m}">${lab}</button>`).join('')}</div>
    <button class="btn sm full" style="margin-top:10px" data-bx="addcustom" data-k="${esc(k)}">Add custom exercise</button></details>
  <button class="lnk" data-bx="pickclose">Close</button></div>`}

function bdSet(path,raw,lim,txt){const c=S.bd,parts=path.split('.');let key=parts[parts.length-1];
  if(parts[0]==='runs'){const i=+parts[1];while(c.runs.length<=i)c.runs.push(clone(c.runs[c.runs.length-1]))}
  let v=txt?String(raw).trim():raw===''?null:+String(raw).replace(',','.');
  if(!txt&&v!=null&&isNaN(v))return;
  if(/m$/.test(key)&&['runm','walkm','warmm'].includes(key)){const real=key.slice(0,-1);v=v==null?0:Math.round(v*60);v=clamp(real,v);setPath(c,[...parts.slice(0,-1),real].join('.'),v);bdMark();return}
  if(!txt&&lim)v=clamp(lim,v);
  if(parts[0]==='sessions'&&key==='target'){const m=String(v).match(/\d+/g);if(m&&m.some(n=>+n>100))v=String(v).replace(/\d+/g,n=>String(Math.min(+n,100)))}
  setPath(c,path,v);
  if(parts[0]==='sessions'&&parts.length===3&&key==='name'){const ss=c.sessions[parts[1]];if(!ss.short||ss.short==='New')ss.short=String(v).slice(0,14)}
  bdMark();
}
async function bdSave(){
  const c=S.bd;
  for(const [k,x] of Object.entries(c.sessions)){if(estMin(x)>180){toast((x.name||'A session')+' is over 3 hours. Shorten it to save.');return}
    if(!x.name)x.name='Session '+k;if(!x.short)x.short=x.name.slice(0,14)}
  for(let i=0;i<c.runs.length;i++)if(runTotal(c.runs[i])>240){toast('Week '+(i+1)+' run is over 4 hours.');return}
  c.sports=c.sports.filter(x=>x.name);c.sports.forEach(x=>{if(!x.emoji)x.emoji='🏅'});
  delete c.tennisDays;if(c.times)delete c.times.tennis;
  try{await S.db.doc('config/program').set(c);S.cfg=clone(c);S.bdDirty=false;toast('Program saved');render()}
  catch(e){toast('Couldn’t save. Check your connection and try again.')}
}
app.addEventListener('change',e=>{const t=e.target;
  if(t.dataset.bp){bdSet(t.dataset.bp,t.value,t.dataset.lim,!!t.dataset.txt);safeRender();return}
  if(t.dataset.bx==='gday'){const d=t.dataset.d;if(t.value)S.bd.gymDays[d]=t.value;else delete S.bd.gymDays[d];bdMark();render();return}
});
app.addEventListener('input',e=>{const t=e.target;if(t.dataset.bx==='q'){S.bdQ=t.value;const pos=t.selectionStart;render();const n=document.getElementById('bdq');if(n){n.focus();n.setSelectionRange(pos,pos)}}});
app.addEventListener('click',e=>{const b=e.target.closest('[data-bx]');if(!b||b.tagName==='SELECT'||b.tagName==='INPUT')return;const a=b.dataset.bx,c=S.bd;if(!c)return;
  const k=b.dataset.k,i=+b.dataset.i,d=+b.dataset.d;
  if(a==='rday'){c.runDays=c.runDays.includes(d)?c.runDays.filter(x=>x!==d):[...c.runDays,d].sort();bdMark();render();return}
  if(a==='sday'){const x=c.sports.find(s=>s.id===b.dataset.s);if(!x)return;x.days=x.days||[];x.days=x.days.includes(d)?x.days.filter(y=>y!==d):[...x.days,d].sort();bdMark();render();return}
  if(a==='opensess'){S.bdOpen=S.bdOpen===k?null:k;S.bdPick=null;render();return}
  if(a==='addsess'){let n=Object.keys(c.sessions).length+1,key;do{key='S'+n++}while(c.sessions[key]);c.sessions[key]={name:'New session',short:'New',focus:'',length:'',exercises:[]};S.bdOpen=key;S.bdPick=key;bdMark();render();return}
  if(a==='delsess'){if(!confirm('Delete '+(c.sessions[k].name||'this session')+'?'))return;delete c.sessions[k];Object.keys(c.gymDays).forEach(d2=>{if(c.gymDays[d2]===k)delete c.gymDays[d2]});S.bdOpen=null;bdMark();render();return}
  if(a==='exup'||a==='exdn'){const ex=c.sessions[k].exercises,j=a==='exup'?i-1:i+1;if(j<0||j>=ex.length)return;[ex[i],ex[j]]=[ex[j],ex[i]];bdMark();render();return}
  if(a==='exdel'){c.sessions[k].exercises.splice(i,1);bdMark();render();return}
  if(a==='exmus'){const e2=c.sessions[k].exercises[i],m=b.dataset.m;e2.muscles=e2.muscles||[];e2.muscles=e2.muscles.includes(m)?e2.muscles.filter(x=>x!==m):[...e2.muscles,m];e2.targets=e2.muscles.map(x=>(MUS.find(y=>y[0]===x)||[,x])[1]).slice(0,3).join(', ');bdMark();render();return}
  if(a==='pick'){S.bdPick=S.bdPick===k?null:k;S.bdQ='';render();return}
  if(a==='pickclose'){S.bdPick=null;render();return}
  if(a==='addex'){const src=allExercises().find(x=>x.id===b.dataset.id);if(!src)return;const ex={...clone(src)};if(!ex.cue)ex.cue='';c.sessions[k].exercises.push(ex);bdMark();toast(ex.name+' added');render();return}
  if(a==='cxmus'){b.classList.toggle('on');return}
  if(a==='addcustom'){const n=(document.getElementById('cxn').value||'').trim();if(!n){toast('Give it a name first');return}
    const ms=[...document.querySelectorAll('#cxm .pill.on')].map(x=>x.dataset.m),f=document.getElementById('cxf').value.split(',');
    const ex={id:'c-'+slug(n)+'-'+Math.random().toString(36).slice(2,5),name:n.slice(0,40),muscles:ms,fields:f,sets:3,target:f.includes('reps')?'10':'30 sec',rest:60,cue:'',targets:ms.map(x=>(MUS.find(y=>y[0]===x)||[,x])[1]).slice(0,3).join(', ')};
    c.custom=c.custom||[];c.custom.push(ex);c.sessions[k].exercises.push(clone(ex));S.bdCustom=false;bdMark();toast(n+' added');render();return}
  if(a==='rmode'){while(c.runs.length<=i)c.runs.push(clone(c.runs[c.runs.length-1]));const r=c.runs[i];
    if(b.dataset.v==='steady'&&!r.steady)c.runs[i]={steady:true,min:Math.max(10,runTotal(r)-5),warm:r.warm||300};
    else if(b.dataset.v==='int'&&r.steady)c.runs[i]={reps:6,run:60,walk:90,warm:r.warm||300};bdMark();render();return}
  if(a==='wk'){const n=clamp('weeks',c.weeks.length+ +b.dataset.v);while(c.weeks.length<n)c.weeks.push({rir:3,note:''});c.weeks.length=n;if(c.runs.length>n)c.runs.length=n;bdMark();render();return}
  if(a==='deload'){c.weeks[i].deload=!c.weeks[i].deload;bdMark();render();return}
  if(a==='addsport'){c.sports.push({id:uid('s-'),name:'',emoji:'🏅',days:[],time:'18:00',min:60,place:''});bdMark();render();return}
  if(a==='delsport'){const x=c.sports[i];if(!confirm('Remove '+(x.name||'this sport')+'? Past logs stay in your history.'))return;c.sports.splice(i,1);bdMark();render();return}
  if(a==='addhab'){c.habits.push({id:uid('h-'),name:''});bdMark();render();return}
  if(a==='delhab'){c.habits.splice(i,1);bdMark();render();return}
  if(a==='discard'){bdStart();render();toast('Changes discarded');return}
  if(a==='savebd'){bdSave();return}
});
window.addEventListener('beforeunload',e=>{if(S.bdDirty){e.preventDefault();e.returnValue=''}});
