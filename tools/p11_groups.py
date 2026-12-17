import pathlib,sys
p=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'index.html');s=p.read_text()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
a=s.index('function teamsHTML(){');b=s.index('function vFriends(){')
s=s[:a]+r"""const TF={open:false,name:'',sel:{},add:null,addSel:{}};
const gName=t=>t.name||t.members.filter(m=>!m.me).map(m=>m.name).join(', ')||'Group';
function friendPills(sel,skip,fx){const fr=(FR.board||[]).filter(r=>!r.is_me&&!(skip||[]).includes(r.user_id));
  return fr.length?`<div class="pills sm" style="margin:8px 0">${fr.map(r=>`<button class="pill ${sel[r.user_id]?'on':''}" data-fx="${fx}" data-id="${r.user_id}" aria-pressed="${!!sel[r.user_id]}">${esc(r.name||'Friend')}</button>`).join('')}</div>`:'<p class="mute" style="font-size:13px;margin:8px 0">All your friends are already in.</p>'}
function teamsHTML(){
  const T=FR.teams||[],inc=T.filter(t=>t.my_status==='invited'),act=T.filter(t=>t.my_status==='active'),hasFr=(FR.board||[]).some(r=>!r.is_me);
  let h='';
  if(inc.length)h+=`<div class="card"><h3>Group streak invites</h3>${inc.map(t=>`<div class="req"><div><b>🔥 ${esc(gName(t))}</b><small>${esc(t.invited_by_name)} invited you · ${t.members.filter(m=>m.status==='active').length} in it. If anyone misses a planned session, it resets for everyone.</small></div><div class="row" style="flex-wrap:nowrap"><button class="btn sm" data-fx="teamyes" data-id="${t.id}">Join</button><button class="btn sm ghost" data-fx="teamno" data-id="${t.id}">No</button></div></div>`).join('')}</div>`;
  if(!act.length&&!hasFr)return h;
  const chip=m=>m.status==='invited'?`<span>${esc(m.me?'You':m.name)} · invited</span>`:m.planned?`<span class="${m.done>=m.planned?'ok':''}">${esc(m.me?'You':m.name)} ${m.done>=m.planned?'✓':m.done+'/'+m.planned}</span>`:`<span>${esc(m.me?'You':m.name)} · rest</span>`;
  h+=`<div class="sec"><h2>Group streaks</h2><button class="lnk" data-fx="tnew">${TF.open?'Close':'+ New group'}</button></div><div class="card">`;
  if(TF.open)h+=`<div class="team" style="display:block"><b>New group streak</b><input id="tname" maxlength="40" placeholder="Group name (optional), e.g. Morning crew" value="${esc(TF.name)}" style="width:100%;margin-top:8px"><small class="mute" style="display:block;margin-top:8px">Pick friends to invite (up to 7):</small>${friendPills(TF.sel,[],'tsel')}<button class="btn full" data-fx="tcreate" ${Object.values(TF.sel).some(Boolean)?'':'disabled'}>Send invites</button></div>`;
  h+=act.map(t=>{const live=t.started_on,mem=t.members,ids=mem.map(m=>m.id);
    return`<div class="team" style="flex-wrap:wrap"><div class="fl">${live?(t.streak?'🔥'+t.streak:'0'):'⏳'}<small>${live?(t.streak===1?'day':'days'):'waiting'}</small></div><div class="tm"><b>${esc(gName(t))}</b><small>${live?`Best ${t.best} · ${t.today_ok?'today’s locked in':mem.some(m=>m.status==='active'&&m.planned)?'today in progress':'rest day for everyone'}`:'Starts when someone joins'}</small><div class="tst">${mem.map(chip).join('')}</div></div>
      <div style="display:flex;flex-direction:column;gap:6px;align-items:flex-end"><button class="lnk" style="font-size:12px" data-fx="tadd" data-id="${t.id}">+ Add</button><button class="lnk" style="font-size:12px" data-fx="tleave" data-id="${t.id}" data-n="${esc(gName(t))}">Leave</button></div>
      ${TF.add===t.id?`<div style="flex-basis:100%">${friendPills(TF.addSel,ids,'taddsel')}<button class="btn sm" data-fx="taddgo" data-id="${t.id}" ${Object.values(TF.addSel).some(Boolean)?'':'disabled'}>Invite</button></div>`:''}</div>`}).join('');
  if(!act.length&&!TF.open)h+=`<p class="mute" style="font-size:14px">Start a group with one or more friends. Everyone has to finish their planned sessions each day, or the streak resets for all of you.</p>`;
  return h+`</div>`}
"""+s[b:]
rep("""${(FR.teams||[]).some(t=>t.partner===id)?'':`<button class="cheerbtn" data-fx="team" data-id="${id}" data-n="${esc(r.name)}" aria-label="Start a team streak with ${esc(r.name)}">🔥</button>`}""",
    """<button class="cheerbtn" data-fx="team" data-id="${id}" data-n="${esc(r.name)}" aria-label="Start a streak with ${esc(r.name)}">🔥</button>""")
a=s.index("    if(a==='team'){");b=s.index("\n",s.index("    if(a==='teamend'){"))
s=s[:a]+r"""    if(a==='team'){TF.open=true;TF.sel={[id]:true};TF.name='';render();setTimeout(()=>{const e=document.getElementById('tname');if(e)e.scrollIntoView({block:'center'})},50);return}
    if(a==='tnew'){TF.open=!TF.open;if(TF.open){TF.sel={};TF.name=''}render();return}
    if(a==='tsel'||a==='taddsel'){const n=document.getElementById('tname');if(n)TF.name=n.value;const o=a==='tsel'?TF.sel:TF.addSel;o[id]=!o[id];render();return}
    if(a==='tcreate'){const n=document.getElementById('tname');const fr=Object.keys(TF.sel).filter(k=>TF.sel[k]);const r=await sb.rpc('team_create',{name:n?n.value:'',friends:fr});if(r.error)throw r.error;TF.open=false;TF.sel={};toast('Invites sent 🔥');loadFriends(true);return}
    if(a==='tadd'){TF.add=TF.add===id?null:id;TF.addSel={};render();return}
    if(a==='taddgo'){const fr=Object.keys(TF.addSel).filter(k=>TF.addSel[k]);const r=await sb.rpc('team_add',{t:id,friends:fr});if(r.error)throw r.error;TF.add=null;toast('Invited');loadFriends(true);return}
    if(a==='teamyes'||a==='teamno'){const r=await sb.rpc('team_respond',{t:id,accept:a==='teamyes'});if(r.error)throw r.error;toast(a==='teamyes'?'You’re in 🔥':'Invite declined');loadFriends(true);return}
    if(a==='tleave'){if(!confirm('Leave '+(b.dataset.n||'this group')+'? The streak carries on for the others.'))return;const r=await sb.rpc('team_leave',{t:id});if(r.error)throw r.error;toast('Left the group');loadFriends(true);return}"""+s[b:]
rep("· 🔥 team streak","· 🔥 group streak")
p.write_text(s);print('ok')
