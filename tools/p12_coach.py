# Streak freezes in the app, beat-last-time comparison, weekly muscle map, AI coach card (undo + feedback).
import re
p='index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)

# ---------- CSS ----------
rep(".tgt{display:flex;",""".coachc .cd+.cd{border-top:1px solid var(--gb);padding-top:12px;margin-top:12px}.coachc h4{font-size:15px;margin:0 0 4px}.coachc p{font-size:14px;margin:0 0 6px}.coachc .when{font-size:12px;color:#7d7d76}.coachc details{font-size:13px;color:#5f6058;margin:4px 0 8px}.coachc details summary{cursor:pointer;font-weight:600;color:#3f403a}.coachc .acts{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.coachc .acts button.on{background:#b3dd10;border-color:#b3dd10}.coachc .undone{font-size:13px;color:#7d7d76}.coachc .cnote{display:flex;gap:8px;margin-top:8px}.coachc .cnote input{flex:1;min-width:0;border:1px solid var(--gb);border-radius:12px;padding:8px 10px;font:inherit;font-size:14px;background:rgba(255,255,255,.8)}
.cmp{font-size:13px;font-weight:600;margin:6px 0 2px}.cmp.up{color:#3d7a12}.cmp.dn{color:#b4462e}.cmp.eq{color:#6d6e66}
.body .h1{fill:#e3f0b0}.body .h2{fill:#c9e65e}.body .h3{fill:#97bf0a}
.mrow{display:grid;grid-template-columns:104px 1fr 54px;gap:8px;align-items:center;font-size:13px;margin:5px 0}.mbar{height:8px;border-radius:6px;background:rgba(0,0,0,.07);overflow:hidden;position:relative}.mbar i{display:block;height:100%;background:#b3dd10}.mbar b{position:absolute;top:0;bottom:0;background:repeating-linear-gradient(90deg,rgba(179,221,16,.45) 0 3px,transparent 3px 6px)}.mrow small{text-align:right;color:#6d6e66}.mleg{display:flex;gap:12px;font-size:12px;color:#6d6e66;margin-top:8px;flex-wrap:wrap}.mleg span::before{content:'';display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px;background:var(--c)}
.tgt{display:flex;""")

# ---------- streak freezes ----------
rep("const r=await sb.from('day_status').select('day,planned,done,extra').eq('user_id',myId()).order('day');if(!r.error){SS.rows=r.data||[];safeRender()}",
    "const [r,bk]=await Promise.all([sb.from('day_status').select('day,planned,done,extra,frozen').eq('user_id',myId()).order('day'),sb.from('streak_bank').select('available,earned,used').eq('user_id',myId()).maybeSingle()]);if(!bk.error)SS.bank=bk.data||{available:0,earned:0,used:0};if(!r.error){SS.rows=r.data||[];safeRender()}")
rep("rows.forEach(r=>{if(r.planned>r.done)cur=0;else cur+=r.done+r.extra;best=Math.max(best,cur)});",
    "rows.forEach(r=>{if(r.planned>r.done){if(!r.frozen)cur=0}else cur+=r.done+r.extra;best=Math.max(best,cur)});")
rep("${o.freezes?`<span class=\"chip\">${o.freezes} streak freeze${o.freezes===1?'':'s'}</span>`:''}",
    "${SS.bank&&SS.bank.available?`<span class=\"chip\" title=\"A missed day uses one automatically, so your streaks survive\">🧊 ${SS.bank.available} streak freeze${SS.bank.available===1?'':'s'}</span>`:''}")

# ---------- beat last time ----------
rep("""    if(cur.some(x=>x&&x.done)){const fl=(g&&g.feel&&g.feel[ex.id])||'';""","""    h+=cmpLast(cur,last);
    if(cur.some(x=>x&&x.done)){const fl=(g&&g.feel&&g.feel[ex.id])||'';""")
rep("function bestBefore(id,date){","""// Compares the sets done so far with the same sets last time: weight × reps (estimated strength), or reps / seconds.
function setScore(x){if(!x)return 0;const kg=+x.kg||0,r=+x.reps||0,sec=+x.sec||0;return kg>0&&r>0?kg*(1+r/30):kg>0&&sec>0?kg*sec/30:r||sec}
function cmpLast(cur,last){if(!last||!last.sets.length)return'';const done=(cur||[]).map((x,i)=>[x,i]).filter(([x])=>x&&x.done);if(!done.length)return'';
  let a=0,b=0;done.forEach(([x,i])=>{a+=setScore(x);b+=setScore(last.sets[Math.min(i,last.sets.length-1)])});if(!b)return'';
  const pc=Math.round((a/b-1)*100),k=pc>=1?'up':pc<=-1?'dn':'eq';
  return`<div class="cmp ${k}" role="status">${k==='up'?'▲ Beating last time · +'+pc+'%':k==='dn'?'▼ '+Math.abs(pc)+'% under last time'+(done.length<last.sets.length?' so far':''):'= Matching last time'}</div>`}
function bestBefore(id,date){""")

# ---------- muscle map ----------
rep("""function sessMus(sess){""","""function heatSVG(lv,h){
  const cls={};Object.entries(lv).forEach(([m,v])=>{if(v>0)(BMAP[m]||[]).forEach(x=>{cls[x]=Math.max(cls[x]||0,v)})});
  let g='';[['ant',0],['pos',106]].forEach(([k,ox])=>{g+=`<g transform="translate(${ox} 0)">`;BODY[k].forEach(([m,ps])=>ps.forEach(pt=>{g+=`<polygon points="${pt}"${cls[m]?' class="h'+cls[m]+'"':['head','neck','knees'].includes(m)?' class="nm"':''}/>`}));g+='</g>'});
  return`<svg class="body" viewBox="0 -2 206 216" style="height:${h}px" role="img" aria-label="This week's muscles, darker means more sets">${g}<text x="50" y="211">Front</text><text x="156" y="211">Back</text></svg>`}
// Weekly hard sets per muscle: the first muscle listed on an exercise counts a full set, the others half.
const MTARGET={quads:10,glutes:10,hamstrings:8,chest:8,lats:8,upperback:8,shoulders:6,reardelts:6,biceps:5,triceps:5,core:6,obliques:4,calves:5,lowerback:4,forearms:3};
function muscleWeek(){
  const ws=weekStartOf(today()),td=today(),done={},left={},ex={};
  Object.values(S.cfg.sessions||{}).forEach(s=>(s.exercises||[]).forEach(e=>{ex[e.id]=e}));
  const add=(o,e,n)=>(e.muscles||[]).forEach((m,i)=>{o[m]=(o[m]||0)+n*(i?0.5:1)});
  for(let i=0;i<7;i++){const d=addD(ws,i),l=L(d),g=l.gym;
    if(g&&g.sets)for(const id in g.sets){const e=ex[id];if(e)add(done,e,(g.sets[id]||[]).filter(x=>x&&x.done).length)}
    if(d>=td&&!(g&&g.done)){const p=plan(d).find(x=>x.k==='gym'),ss=p&&S.cfg.sessions[p.s];if(ss)ss.exercises.forEach(e=>{const n=Math.max(0,(+e.sets||3)-((g&&g.sets&&(g.sets[e.id]||[]).filter(x=>x&&x.done).length)||0));add(left,e,n)})}}
  return{done,left}}
function muscleHTML(){
  const {done,left}=muscleWeek(),lv={},rows=[];let lag=[];
  MUS.forEach(([m,nm])=>{const t=MTARGET[m]||6,d=Math.round((done[m]||0)*10)/10,lf=Math.round((left[m]||0)*10)/10;
    lv[m]=d<=0?0:d<t*0.5?1:d<t?2:3;
    if(d+lf<t*0.6)lag.push(nm.toLowerCase());
    rows.push(`<div class="mrow"><span>${esc(nm)}</span><div class="mbar" aria-hidden="true"><i style="width:${Math.min(100,d/t*100)}%"></i>${lf?`<b style="left:${Math.min(100,d/t*100)}%;width:${Math.max(0,Math.min(100,(d+lf)/t*100)-Math.min(100,d/t*100))}%"></b>`:''}</div><small>${fmtN(d)}/${t}</small></div>`)});
  return`<div class="sec"><h2>Muscles this week</h2><em>sets done</em></div><div class="card"><div style="display:flex;justify-content:center">${heatSVG(lv,170)}</div>
  <div class="mleg"><span style="--c:#e3f0b0">Started</span><span style="--c:#c9e65e">Getting there</span><span style="--c:#97bf0a">Target hit</span></div>
  ${lag.length?`<p style="font-size:14px;margin:10px 0 0"><b>Light this week:</b> ${esc(lag.join(', '))}. Even with the sessions still planned, these stay under target. Your coach checks this when it reviews your plan.</p>`:`<p class="mute" style="font-size:13px;margin:10px 0 0">Every muscle group is on track to hit its weekly target with the sessions still planned.</p>`}
  <details style="margin-top:10px"><summary>Sets per muscle</summary>${rows.join('')}<p class="mute" style="font-size:12px;margin-top:8px">Solid bar: done. Striped: still planned this week. Targets are a sensible weekly minimum for building strength alongside tennis and running.</p></details></div>`}
const fmtN=n=>Number.isInteger(n)?String(n):n.toFixed(1);
function sessMus(sess){""")
rep("""  h+=`<div class="sec"><h2>Strength</h2>""","""  h+=muscleHTML();
  h+=`<div class="sec"><h2>Strength</h2>""")

# ---------- AI coach card ----------
rep("const SS={rows:null,at:0};","""const SS={rows:null,at:0,bank:null};
const CO={rows:null,at:0,note:null};
async function loadCoach(force){const sb=sbx();if(!sb||!myId()||(!force&&Date.now()-CO.at<60000))return;CO.at=Date.now();
  try{const r=await sb.from('coach_decisions').select('id,created_at,title,summary,reasoning,evidence,expected,changed,feedback,feedback_note,undone_at,seen_at,outcome,outcome_score').eq('user_id',myId()).gte('created_at',new Date(Date.now()-10*864e5).toISOString()).order('created_at',{ascending:false}).limit(6);
    if(!r.error){CO.rows=r.data||[];safeRender();const un=CO.rows.filter(x=>!x.seen_at).map(x=>x.id);if(un.length)sb.from('coach_decisions').update({seen_at:new Date().toISOString()}).in('id',un).then(()=>{})}}catch(e){}}
function agoTxt(t){const m=Math.round((Date.now()-new Date(t).getTime())/6e4);return m<60?Math.max(1,m)+' min ago':m<1440?Math.round(m/60)+' h ago':Math.round(m/1440)+' d ago'}
function coachHTML(){
  if(CO.rows===null)loadCoach(false);const rows=(CO.rows||[]).slice(0,3);
  if(!rows.length)return`<div class="card coachc"><h4>🐾 Your AI coach</h4><p class="mute" style="font-size:14px;margin:0">Every morning it reads your Whoop recovery, sleep and last sessions, adjusts your plan if needed, and tells you why here. It grades its own calls later, so it gets better at coaching you.</p></div>`;
  return`<div class="sec"><h2>From your coach</h2><em>AI</em></div><div class="card coachc">${rows.map(d=>`<div class="cd"><h4>🐾 ${esc(d.title)}</h4><div class="when">${agoTxt(d.created_at)}${d.changed?' · plan changed':''}${d.outcome_score===1?' · ✓ worked':d.outcome_score===-1?' · ✗ didn’t work, noted':''}</div>
    ${d.summary?`<p style="margin-top:6px">${esc(d.summary)}</p>`:''}
    <details><summary>Why</summary><p style="font-size:13px;margin:6px 0">${esc(d.reasoning||'')}</p>${d.expected?`<p style="font-size:13px;margin:0"><b>Expecting:</b> ${esc(d.expected)}</p>`:''}${d.outcome?`<p style="font-size:13px;margin:6px 0 0"><b>Result:</b> ${esc(d.outcome)}</p>`:''}</details>
    <div class="acts"><button class="btn ghost sm ${d.feedback==='up'?'on':''}" data-fx="cfb" data-id="${d.id}" data-v="up" aria-pressed="${d.feedback==='up'}" aria-label="Good call">👍</button><button class="btn ghost sm ${d.feedback==='down'?'on':''}" data-fx="cfb" data-id="${d.id}" data-v="down" aria-pressed="${d.feedback==='down'}" aria-label="Bad call">👎</button>${d.changed?(d.undone_at?'<span class="undone">Undone</span>':`<button class="btn ghost sm" data-fx="cundo" data-id="${d.id}">Undo</button>`):''}</div>
    ${CO.note===d.id?`<div class="cnote"><input id="cnote" maxlength="300" placeholder="What should the coach do differently? (optional)" value="${esc(d.feedback_note||'')}" aria-label="Note for your coach"><button class="btn sm" data-fx="cnote" data-id="${d.id}">Send</button></div>`:d.feedback_note?`<p class="when" style="margin-top:6px">Your note: ${esc(d.feedback_note)}</p>`:''}</div>`).join('')}</div>`}
const stab=o=>JSON.stringify(o,(k,v)=>v&&typeof v==='object'&&!Array.isArray(v)?Object.keys(v).sort().reduce((a,x)=>(a[x]=v[x],a),{}):v);
const same=(a,b)=>stab(a)===stab(b),isObj=v=>v&&typeof v==='object'&&!Array.isArray(v);
// Puts back what the coach changed, part by part, but only where you haven't changed it again since.
function revertPart(cur,b,a,depth,max,st){new Set([...Object.keys(b||{}),...Object.keys(a||{})]).forEach(k=>{const bv=(b||{})[k],av=(a||{})[k];if(same(bv,av))return;
  if(depth<max&&isObj(bv)&&isObj(av)&&isObj(cur[k])){revertPart(cur[k],bv,av,depth+1,max,st);return}
  if(same(cur[k],av)){if(bv===undefined)delete cur[k];else cur[k]=clone(bv);st.n++}else st.skip++})}
async function coachUndo(id){const sb=sbx();const r=await sb.from('coach_decisions').select('before,after').eq('id',id).single();if(r.error||!r.data.before)throw r.error||new Error('nothing to undo');
  const {before,after}=r.data,st={n:0,skip:0};
  const c=clone(S.cfg);revertPart(c,before.program||{},after.program||{},0,2,st);
  const ov=clone((S.set&&S.set.dayOv)||{});const n0=st.n;revertPart(ov,before.dayOv||{},after.dayOv||{},0,1,st);
  if(st.n){await S.db.doc('config/program').set(c);S.cfg=c;if(st.n>n0){S.set={...S.set,dayOv:ov};saveSet()}}
  await sb.from('coach_decisions').update({undone_at:new Date().toISOString()}).eq('id',id);
  const d=(CO.rows||[]).find(x=>x.id===id);if(d)d.undone_at=new Date().toISOString();
  toast(st.skip?(st.n?'Partly undone: you changed some of it since':'Already changed since, nothing to undo'):'Undone. Your coach will take note');render()}""")

rep("  if(isToday){loadHealth(false);const hc=recoveryHTML(date,plan(date));if(hc)h+=hc}",
    "  if(isToday){loadHealth(false);const hc=recoveryHTML(date,plan(date));if(hc)h+=hc;h+=coachHTML()}")

rep("    if(a==='sh'){","""    if(a==='cfb'){const d=(CO.rows||[]).find(x=>x.id===id);if(!d)return;const v=d.feedback===b.dataset.v?null:b.dataset.v;d.feedback=v;CO.note=v==='down'?id:null;render();if(v==='down')setTimeout(()=>{const i=document.getElementById('cnote');if(i)i.focus()},50);const r=await sb.from('coach_decisions').update({feedback:v}).eq('id',id);if(r.error)throw r.error;return}
    if(a==='cnote'){const d=(CO.rows||[]).find(x=>x.id===id),i=document.getElementById('cnote');if(!d||!i)return;const t=i.value.trim().slice(0,300);d.feedback_note=t||null;CO.note=null;render();const r=await sb.from('coach_decisions').update({feedback_note:t||null}).eq('id',id);if(r.error)throw r.error;toast('Sent to your coach');return}
    if(a==='cundo'){b.disabled=true;await coachUndo(id);return}
    if(a==='sh'){""")

rep("      typeof loadDayStatus==='function'?loadDayStatus(true):0,","      typeof loadDayStatus==='function'?loadDayStatus(true):0,\n      typeof loadCoach==='function'?loadCoach(true):0,")
open(p,'w').write(s)
print('ok')
