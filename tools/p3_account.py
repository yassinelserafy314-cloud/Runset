"""Patch 3: connector address and connected apps in Settings → Account."""
import pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
s = P.read_text()
old = '<button class="btn ghost sm" data-rs="signout">Sign out</button></div></div>`;'
assert s.count(old) == 1
s = s.replace(old, '<button class="btn ghost sm" data-rs="signout">Sign out</button></div>'
  '<div class="srow"><div><b>Claude connector</b><small>Let your Claude coach you. In Claude: Settings → Connectors → Add custom connector, then paste this address.</small></div><button class="btn ghost sm" data-rs="copymcp">Copy</button></div>'
  '<div class="srow"><div><b>Connected apps</b><small id="grants">Apps you’ve allowed into your Runset account</small></div><button class="btn ghost sm" data-rs="grants">Show</button></div></div>`;')
old2 = "<script>document.addEventListener('click',e=>{const b=e.target.closest('[data-rs=\"signout\"]');if(b&&confirm('Sign out of Runset on this device?'))RS.signOut()});</script>"
assert s.count(old2) == 1
s = s.replace(old2, r"""<script>
document.addEventListener('click',async e=>{const b=e.target.closest('[data-rs]');if(!b)return;const a=b.dataset.rs;
  const say=t=>{const d=document.createElement('div');d.className='toast';d.textContent=t;document.body.append(d);setTimeout(()=>d.remove(),2300)};
  if(a==='signout'){if(confirm('Sign out of Runset on this device?'))RS.signOut();return}
  if(a==='copymcp'){const u='https://rqkwcvilkpokxackjhvo.supabase.co/functions/v1/mcp';try{await navigator.clipboard.writeText(u);say('Connector address copied')}catch(x){prompt('Copy this address',u)}return}
  if(a==='grants'){const el=document.getElementById('grants');el.textContent='Loading…';const r=await RS.sb.auth.oauth.listGrants();
    if(r.error){el.textContent='Couldn’t load: '+r.error.message;return}const g=r.data||[];
    el.innerHTML=g.length?g.map(x=>`<span style="display:flex;justify-content:space-between;gap:8px;align-items:center;margin-top:6px"><span>${String(x.client_name||x.client&&x.client.name||'App').replace(/[<>&]/g,'')}</span><button class="lnk" style="color:var(--red)" data-rs="revoke" data-c="${String(x.client_id||x.client&&x.client.id||'').replace(/[^\w-]/g,'')}">Disconnect</button></span>`).join(''):'No apps connected yet.';return}
  if(a==='revoke'){if(!confirm('Disconnect this app from Runset?'))return;const r=await RS.sb.auth.oauth.revokeGrant({clientId:b.dataset.c});if(r.error){say(r.error.message);return}say('Disconnected');b.closest('span').remove();return}
});
</script>""")
P.write_text(s)
print('ok')
