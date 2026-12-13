/* ---------- friends ---------- */
const FR={board:null,reqIn:[],reqOut:[],cheers:[],invite:null,share:null,loading:false,err:null,at:0,cheered:{}};
const sbx=()=>window.RS&&RS.sb;
const myId=()=>window.RS&&RS.uid&&RS.uid();
function friendPet(p,lv){p=p||{};const breed=BREEDS[p.breed]?p.breed:'golden';return{name:p.name||'Pup',breed,coat:coatOf(breed,p.coat).key,equip:p.equip||{neck:'collar'},stage:stageOf(lv||1)}}
async function loadFriends(force){
  const sb=sbx();if(!sb||FR.loading)return;if(!force&&Date.now()-FR.at<20000&&FR.board)return;
  FR.loading=true;FR.err=null;
  try{
    const me=myId();
    const [b,ri,ro,ch,inv,pr]=await Promise.all([
      sb.rpc('friend_board'),
      sb.from('workout_requests').select('*').eq('to_user',me).eq('status','pending').order('created_at'),
      sb.from('workout_requests').select('*').eq('from_user',me).in('status',['pending','accepted','declined']).order('created_at',{ascending:false}).limit(20),
      sb.from('cheers').select('*').or(`to_user.eq.${me},from_user.eq.${me}`).gte('day',addD(today(),-6)).order('created_at',{ascending:false}),
      sb.from('invites').select('code').eq('owner',me).order('created_at').limit(1),
      sb.from('profiles').select('share').eq('id',me).maybeSingle()]);
    const e=[b,ri,ro,ch,inv,pr].find(x=>x.error);if(e)throw e.error;
    FR.board=b.data||[];FR.reqIn=ri.data||[];FR.reqOut=ro.data||[];
    FR.cheers=(ch.data||[]).filter(c=>c.to_user===me);
    FR.cheered={};(ch.data||[]).filter(c=>c.from_user===me&&c.day===today()).forEach(c=>{FR.cheered[c.to_user]=1});
    FR.share=(pr.data&&pr.data.share)||{prs:false,details:false};
    FR.invite=inv.data&&inv.data[0]?inv.data[0].code:null;
    FR.at=Date.now();
  }catch(x){FR.err='Couldn’t load friends. Check your connection.'}
  FR.loading=false;if(S.view==='friends'||S.view==='today')safeRender();
}
const nameOf=id=>{const r=(FR.board||[]).find(x=>x.user_id===id);return r?(r.name||'A friend'):'A friend'};
function inviteURL(){return FR.invite?location.origin+location.pathname+'?invite='+FR.invite:''}
function vFriends(){
  loadFriends(false);
  let h=topbar()+`<div class="ttl"><div class="tr"><h1>Friends</h1></div><p>This week, ranked by sessions done against each person’s own plan.</p></div><div class="save" id="save"></div>`;
  if(FR.err)h+=`<div class="banner">${esc(FR.err)} <button class="lnk" data-fx="reload">Try again</button></div>`;
  if(!FR.board){app.innerHTML=h+'<p class="mute">Loading…</p>';return}
  const unseen=FR.cheers.filter(c=>!c.seen);
  if(unseen.length)h+=`<div class="card"><h3>Cheers for you</h3>${unseen.map(c=>`<div class="req"><div><b>${esc(c.emoji)} ${esc(nameOf(c.from_user))}</b><small>${c.day===today()?'Today':shortDay(c.day)}</small></div></div>`).join('')}<button class="btn ghost sm full" style="margin-top:8px" data-fx="seen">Thanks!</button></div>`;
  if(FR.reqIn.length)h+=`<div class="sec"><h2>Workout requests</h2></div><div class="card">${FR.reqIn.map(r=>`<div class="req"><div><b>${esc(nameOf(r.from_user))}</b><small>wants a copy of ${esc(r.session_name)}</small></div><div class="row" style="flex-wrap:nowrap"><button class="btn sm" data-fx="share" data-id="${r.id}">Share</button><button class="btn ghost sm" data-fx="decline" data-id="${r.id}">No</button></div></div>`).join('')}</div>`;
  const acc=FR.reqOut.filter(r=>r.status==='accepted');
  if(acc.length)h+=`<div class="sec"><h2>Shared with you</h2></div><div class="card">${acc.map(r=>`<div class="req"><div><b>${esc(r.session_name)}</b><small>from ${esc(nameOf(r.to_user))}</small></div><button class="btn sm" data-fx="import" data-id="${r.id}">Add to my program</button></div>`).join('')}</div>`;
  const rows=[...FR.board].map(r=>{const fresh=r.week_start===weekStartOf(today());return{...r,done:fresh?r.week_done:0,planned:fresh?r.week_planned:0}})
    .sort((a,b)=>(b.planned?b.done/b.planned:0)-(a.planned?a.done/a.planned:0)||b.done-a.done||b.xp-a.xp);
  h+=`<div class="sec"><h2>This week</h2><em>${rows.length} ${rows.length===1?'person':'people'}</em></div><div class="card"><ul class="fb">${rows.map((r,i)=>{const pct=r.planned?Math.min(1,r.done/r.planned):0;
    return`<li class="${r.is_me?'me':''}"><span class="rk">${i+1}</span><span class="fav">${pupSVG(friendPet(r.pet,r.level),{mini:true,still:true})}</span><div class="fm"><b>${esc(r.is_me?'You':r.name||'Friend')}</b><small>Level ${r.level} · ${r.streak?r.streak+'-week streak':'no streak yet'} · ${r.done}/${r.planned||0} sessions</small><div class="fbar"><i style="width:${(pct*100).toFixed(0)}%"></i></div>${r.last_session&&!r.is_me?`<small>Last: ${esc(r.last_session.text)}</small>`:''}${r.prs&&r.prs.length&&!r.is_me?`<small>Best: ${esc(r.prs[0].text)}</small>`:''}</div>
    ${r.is_me?'':`<div style="display:flex;flex-direction:column;gap:6px;align-items:flex-end"><button class="cheerbtn ${FR.cheered[r.user_id]?'on':''}" data-fx="cheer" data-id="${r.user_id}" aria-label="Cheer ${esc(r.name)}">${FR.cheered[r.user_id]?'👏 Sent':'👏'}</button>${(r.sessions||[]).length?`<button class="lnk" style="font-size:13px" data-fx="ask" data-id="${r.user_id}">Request workout</button>`:''}</div>`}</li>
    ${S.ask===r.user_id?`<li><div class="fm"><small>Ask ${esc(r.name)} for a copy of:</small><div class="pills sm" style="margin-top:6px">${r.sessions.map(s=>`<button class="pill" data-fx="askgo" data-id="${r.user_id}" data-k="${esc(s.key)}" data-n="${esc(s.name)}">${esc(s.name)}</button>`).join('')}</div></div></li>`:''}`}).join('')}</ul>
    ${rows.length<2?'<p class="mute" style="margin-top:8px">Invite a friend below to start comparing.</p>':''}</div>`;
  const pend=FR.reqOut.filter(r=>r.status==='pending');
  if(pend.length)h+=`<p class="mute" style="font-size:13px;margin:8px 4px">Waiting on: ${pend.map(r=>esc(r.session_name)+' from '+esc(nameOf(r.to_user))).join(', ')}</p>`;
  h+=`<div class="sec"><h2>Invite</h2></div><div class="card">${FR.invite?`<p class="mute" style="font-size:14px;margin-bottom:10px">Anyone who opens this link and signs in becomes your friend.</p><div class="invite"><input readonly value="${esc(inviteURL())}" aria-label="Invite link"><button class="btn sm" data-fx="shareinv">Share</button></div>`:`<button class="btn full" data-fx="mkinv">Create invite link</button>`}</div>`;
  h+=`<div class="sec"><h2>What friends see</h2></div><div class="card"><div class="srow"><div><b>Pup, level, streak, sessions this week</b><small>Always shared with friends</small></div></div>
    <div class="srow"><div><b>Personal records</b><small>Your best lifts</small></div><button class="tog ${FR.share.prs?'on':''}" data-fx="sh" data-k="prs" role="switch" aria-checked="${!!FR.share.prs}" aria-label="Share personal records"></button></div>
    <div class="srow"><div><b>Last session</b><small>e.g. “Run · 3.1 km in 28 min”</small></div><button class="tog ${FR.share.details?'on':''}" data-fx="sh" data-k="details" role="switch" aria-checked="${!!FR.share.details}" aria-label="Share last session"></button></div>
    <p class="mute" style="font-size:13px;margin-top:8px">Check-ins (sleep, energy, pain) are never shared.</p></div>`;
  const fr=rows.filter(r=>!r.is_me);
  if(fr.length)h+=`<details class="card" style="margin-top:16px"><summary>Manage friends</summary>${fr.map(r=>`<div class="req"><b>${esc(r.name||'Friend')}</b><button class="lnk" style="color:var(--red)" data-fx="unfriend" data-id="${r.user_id}">Remove</button></div>`).join('')}</details>`;
  app.innerHTML=h;
}
function weekStartOf(d){const x=pd(d);x.setDate(x.getDate()-((x.getDay()+6)%7));return ds(x)}
app.addEventListener('click',async e=>{const b=e.target.closest('[data-fx]');if(!b)return;const a=b.dataset.fx,sb=sbx(),id=b.dataset.id;if(!sb)return;
  try{
    if(a==='reload'){loadFriends(true);return}
    if(a==='cheer'){if(FR.cheered[id])return;FR.cheered[id]=1;render();const r=await sb.from('cheers').insert({to_user:id,emoji:'👏'});if(r.error&&r.error.code!=='23505')throw r.error;toast('Cheer sent');return}
    if(a==='seen'){await sb.from('cheers').update({seen:true}).eq('to_user',myId()).eq('seen',false);FR.cheers.forEach(c=>c.seen=true);render();return}
    if(a==='ask'){S.ask=S.ask===id?null:id;render();return}
    if(a==='askgo'){const r=await sb.from('workout_requests').insert({to_user:id,session_key:b.dataset.k,session_name:b.dataset.n});if(r.error)throw r.error;S.ask=null;toast('Request sent to '+nameOf(id));loadFriends(true);return}
    if(a==='share'||a==='decline'){const rq=FR.reqIn.find(x=>String(x.id)===id);if(!rq)return;
      let sess=null;if(a==='share'){sess=S.cfg&&S.cfg.sessions&&S.cfg.sessions[rq.session_key];if(!sess){toast('That session isn’t in your program any more');return}sess=JSON.parse(JSON.stringify(sess))}
      const r=await sb.rpc('respond_request',{req_id:rq.id,accept:a==='share',session:sess});if(r.error)throw r.error;toast(a==='share'?'Shared':'Declined');loadFriends(true);return}
    if(a==='import'){const rq=FR.reqOut.find(x=>String(x.id)===id);if(!rq||!rq.payload)return;
      const c=JSON.parse(JSON.stringify(S.cfg&&Object.keys(S.cfg).length?S.cfg:blankProgram()));c.sessions=c.sessions||{};
      let n=Object.keys(c.sessions).length+1,key;do{key='S'+n++}while(c.sessions[key]);
      const p=rq.payload;c.sessions[key]={...p,name:(p.name||rq.session_name)+' ('+nameOf(rq.to_user)+')',short:(p.short||'Shared').slice(0,14)};
      await S.db.doc('config/program').set(c);S.cfg=c;S.bd=null;
      await sb.from('workout_requests').update({status:'imported'}).eq('id',rq.id);
      toast('Added. Pick a day for it in Program.');loadFriends(true);return}
    if(a==='mkinv'){const r=await sb.from('invites').insert({}).select('code').single();if(r.error)throw r.error;FR.invite=r.data.code;render();return}
    if(a==='shareinv'){const u=inviteURL();if(navigator.share){try{await navigator.share({title:'Train with me on Runset',text:'Join me on Runset, and our pups can compare progress.',url:u})}catch(x){}}else{try{await navigator.clipboard.writeText(u);toast('Link copied')}catch(x){toast('Copy the link above')}}return}
    if(a==='sh'){const k=b.dataset.k;FR.share={...FR.share,[k]:!FR.share[k]};render();const r=await sb.from('profiles').update({share:FR.share}).eq('id',myId());if(r.error)throw r.error;pushStats(true);return}
    if(a==='unfriend'){if(!confirm('Remove '+nameOf(id)+' as a friend?'))return;const r=await sb.rpc('remove_friend',{other:id});if(r.error)throw r.error;toast('Removed');loadFriends(true);return}
  }catch(x){toast((x&&x.message)||'Something went wrong. Try again.')}
});

/* publish my weekly summary for the board */
let lastStats='';
function lastSessionText(){const ks=Object.keys(S.logs).sort().reverse();
  for(const k of ks){const l=S.logs[k];
    if(l.gym&&l.gym.done){const s=S.cfg&&S.cfg.sessions&&S.cfg.sessions[l.gym.session];let n=0;Object.values(l.gym.sets||{}).forEach(a=>(a||[]).forEach(x=>{if(x&&x.done)n++}));return{date:k,text:(s?s.name:'Gym')+' · '+n+' sets'}}
    if(l.run&&l.run.done)return{date:k,text:'Run'+(l.run.km?' · '+l.run.km+' km':'')+(l.run.min?' in '+l.run.min+' min':'')};
    for(const id in l)if(!NONSP.includes(id)&&l[id]&&l[id].done)return{date:k,text:sportOf(id).name+(l[id].min?' · '+l[id].min+' min':'')};
  }return null}
function pushStats(force){
  const sb=sbx(),o=S.o;if(!sb||!o||!S.cfg||!S.logsReady||!myId())return;
  const ws=weekStartOf(today());let done=0,planned=0;const bt={};
  for(let i=0;i<7;i++){const d=addD(ws,i),l=L(d);main(plan(d)).forEach(p=>{const kk=isSp(p.k)?sportOf(p.k).name:p.k;bt[kk]=bt[kk]||[0,0];bt[kk][1]++;planned++;if(isDone(l,p.k)){done++;bt[kk][0]++}})}
  const exName=id=>{for(const s of Object.values(S.cfg.sessions||{}))for(const e of s.exercises||[])if(e.id===id)return e.name;return id};
  const prs=o.prs.slice(-5).reverse().map(p=>({text:exName(p.id)+' '+(p.kg?p.kg+' kg × ':'')+p.reps,date:p.date}));
  const pet=(S.set&&S.set.pet)||{},cfg=petCfg();
  const row={user_id:myId(),level:o.level,xp:o.total,streak:o.streak,week_start:ws,week_done:done,week_planned:planned,by_type:bt,ach:o.ach.filter(a=>a.got).map(a=>a.n),prs,last_session:lastSessionText(),
    sessions:Object.entries(S.cfg.sessions||{}).map(([key,s])=>({key,name:s.name}))};
  const prof={name:(S.set&&S.set.name)||'',pet:{name:pet.name||'Pup',breed:cfg.breed,coat:cfg.coat,equip:cfg.equip}};
  const sig=JSON.stringify([row,prof]);if(!force&&sig===lastStats)return;lastStats=sig;
  clearTimeout(pushStats.t);pushStats.t=setTimeout(async()=>{try{await sb.from('stats').upsert(row,{onConflict:'user_id'});await sb.from('profiles').update(prof).eq('id',myId())}catch(x){lastStats=''}},force?0:2500);
}
async function acceptPendingInvite(){let code=null;try{code=localStorage.getItem('rs_invite')}catch(x){}if(!code||!sbx())return;
  try{localStorage.removeItem('rs_invite')}catch(x){}
  const r=await sbx().rpc('accept_invite',{invite_code:code});
  if(r.error){toast(r.error.message||'Invite link didn’t work');return}
  if(r.data!=='self'){toast('You and '+r.data+' are now friends');FR.at=0;location.hash='friends'}}
