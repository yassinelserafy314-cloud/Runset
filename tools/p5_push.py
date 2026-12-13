"""Patch 5: push notifications toggle in Settings."""
import pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
s = P.read_text()
def sw(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: raise SystemExit(f'{c} matches (want {n}) for: {old[:90]!r}')
    s = s.replace(old, new)
sw('<div class="srow"><div><b>Claude connector</b>',
   '<div class="srow"><div><b>Notifications</b><small id="pushst">Messages, nudges, cheers and requests on this phone</small></div><button class="btn ghost sm" data-rs="push" id="pushbtn">Turn on</button></div><div class="srow"><div><b>Claude connector</b>')
sw("  if(a==='grants'){", r"""  if(a==='push'){const st=document.getElementById('pushst'),bt=document.getElementById('pushbtn');
    const ios=/iPhone|iPad|iPod/.test(navigator.userAgent),standalone=navigator.standalone||matchMedia('(display-mode: standalone)').matches;
    if(!('serviceWorker' in navigator)||!('PushManager' in window)||!('Notification' in window)){st.textContent=ios&&!standalone?'Add Runset to your Home Screen first (Share → Add to Home Screen), then open it from there and turn this on.':'This browser can’t show notifications.';return}
    try{const reg=await navigator.serviceWorker.ready;let sub=await reg.pushManager.getSubscription();
      if(sub&&b.dataset.on==='1'){await RS.sb.from('push_subscriptions').delete().eq('endpoint',sub.endpoint);await sub.unsubscribe();b.dataset.on='0';bt.textContent='Turn on';st.textContent='Off on this phone';say('Notifications off');return}
      const perm=await Notification.requestPermission();if(perm!=='granted'){st.textContent='Notifications are blocked. Turn them on for Runset in your phone’s Settings → Notifications.';return}
      const k=await RS.sb.rpc('vapid_public_key');if(k.error||!k.data)throw new Error('Couldn’t reach Runset');
      const raw=atob(k.data.replace(/-/g,'+').replace(/_/g,'/')+'='.repeat((4-k.data.length%4)%4)),key=Uint8Array.from(raw,ch=>ch.charCodeAt(0));
      if(!sub)sub=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:key});
      const j=sub.toJSON(),r=await RS.sb.from('push_subscriptions').upsert({endpoint:j.endpoint,p256dh:j.keys.p256dh,auth:j.keys.auth},{onConflict:'endpoint'});if(r.error)throw r.error;
      b.dataset.on='1';bt.textContent='Turn off';st.textContent='On for this phone';say('Notifications on')}catch(x){st.textContent='Couldn’t turn on: '+(x&&x.message||x)}
    return}
  if(a==='grants'){""")
sw("</body>", """<script>
if('serviceWorker' in navigator){navigator.serviceWorker.register('sw.js').catch(()=>{});
  const upd=async()=>{const bt=document.getElementById('pushbtn');if(!bt||bt.dataset.chk)return;bt.dataset.chk='1';try{const reg=await navigator.serviceWorker.ready,sub=await reg.pushManager.getSubscription();if(sub&&Notification.permission==='granted'){bt.dataset.on='1';bt.textContent='Turn off';document.getElementById('pushst').textContent='On for this phone'}}catch(x){}};
  new MutationObserver(upd).observe(document.getElementById('app'),{childList:true})}
</script>
</body>""")
P.write_text(s)
print('ok')
