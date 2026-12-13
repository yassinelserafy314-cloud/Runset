"""Patch 4: activity feed, reactions, nudges and chat."""
import pathlib
R = pathlib.Path(__file__).resolve().parent.parent
P = R / 'index.html'
s = P.read_text()

def sw(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit(f'{c} matches (want {n}) for: {old[:90]!r}')
    s = s.replace(old, new)

# swap in the new friends module
a = s.index('/* ---------- friends ---------- */')
b = s.index('\n/* ---------- events ---------- */')
s = s[:a] + (R / 'src/friends.js').read_text() + s[b:]

# views and routing
sw("else if(S.view==='friends')vFriends();", "else if(S.view==='friends')vFriends();else if(S.view==='chat')vChat();")
sw("S.view=['week','progress','settings','pup','build','friends'].includes(v)?v:'today';",
   "S.view=['week','progress','settings','pup','build','friends'].includes(v)?v:v.startsWith('chat-')?'chat':'today';if(S.view==='chat'){const w=v.slice(5);if(CH.with!==w){CH.with=w;CH.msgs=[]}loadChat(w)}document.body.classList.toggle('inchat',S.view==='chat');")
sw("a.dataset.t===(S.view==='build'?'week':S.view)", "a.dataset.t===(S.view==='build'?'week':S.view==='chat'?'friends':S.view)")
sw("if(ft)ft.classList.toggle('badge',FR.cheers.some(x=>!x.seen)||FR.reqIn.length>0);",
   "if(ft)ft.classList.toggle('badge',FR.cheers.some(x=>!x.seen)||FR.reqIn.length>0||unreadCount()>0);")

# Today banner: cheers, nudges, messages
old = s[s.index("  if(isToday){loadFriends(false);const uc="):]
old = old[:old.index('\n')+1]
sw(old, """  if(isToday){loadFriends(false);const uc=FR.cheers.filter(x=>!x.seen),nd=uc.filter(x=>x.kind==='nudge'),cc=uc.filter(x=>x.kind!=='nudge'),um=unreadCount();
    if(nd.length)h+=`<a class="banner" href="#friends" style="display:block;text-decoration:none">👋 <b>${esc(nameOf(nd[0].from_user))}</b>${nd.length>1?' and '+(nd.length-1)+' more':''} nudged you. Time to train?</a>`;
    if(cc.length)h+=`<a class="banner" href="#friends" style="display:block;text-decoration:none">👏 <b>${esc(nameOf(cc[0].from_user))}</b>${cc.length>1?' and '+(cc.length-1)+' more':''} cheered you on.</a>`;
    if(um){const t=FR.threads.find(x=>x.unread);h+=`<a class="banner" href="#chat-${t?t.friend:''}" style="display:block;text-decoration:none">💬 ${um} new message${um>1?'s':''}${t?' from <b>'+esc(nameOf(t.friend))+'</b>':''}</a>`}}
""")

# styles
sw("/* friends */", r"""/* social */
.fav.sm{width:38px;height:38px;flex:none;display:block}.fav.sm svg{width:100%;height:100%}
.facts{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}
.facts .cheerbtn{min-height:36px;min-width:44px;display:inline-grid;place-items:center;text-decoration:none;font-size:17px}
.ftabs{display:flex;margin-bottom:10px}.ftabs button{flex:1;min-height:42px;font-weight:600}
.ub{display:inline-grid;place-items:center;min-width:20px;height:20px;padding:0 6px;border-radius:99px;background:var(--orange);color:#fff;font-size:12px;font-weight:700}
.feed,.threads{list-style:none;margin:0;padding:0}
.feed li{display:flex;gap:10px;padding:12px 0;border-top:1px solid var(--line)}.feed li:first-child{border-top:0;padding-top:0}
.feed p{margin:0;font-size:15px}.feed small{color:var(--mute);font-size:12px}
.rx{display:flex;gap:4px;margin-top:6px}.rx button{min-width:38px;min-height:32px;border-radius:99px;background:var(--soft);font-size:15px;opacity:.75}.rx button.on{background:var(--lime);opacity:1}
.threads li{border-top:1px solid var(--line)}.threads li:first-child{border-top:0}
.threads a{display:flex;align-items:center;gap:10px;padding:10px 0;text-decoration:none;color:inherit}
.threads .fm{flex:1;min-width:0}.threads small{display:block;color:var(--mute);font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.threads .tm{font-size:12px;color:var(--mute)}
body.inchat nav.tabs{display:none}
.chat{display:flex;flex-direction:column;min-height:calc(100vh - 40px)}
.chh{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:10px;padding:10px 0;background:var(--bg)}
.chh small{display:block;color:var(--mute);font-size:12px}
.msgs{flex:1;display:flex;flex-direction:column;gap:6px;padding:8px 0 150px}
.msg{max-width:78%;align-self:flex-start;background:rgba(255,255,255,.85);border:1px solid var(--gb);border-radius:20px 20px 20px 6px;padding:9px 13px}
.msg.me{align-self:flex-end;background:#111;color:#fff;border-color:#111;border-radius:20px 20px 6px 20px}
.msg p{margin:0;white-space:pre-wrap;word-wrap:break-word}.msg small{display:block;font-size:11px;opacity:.6;margin-top:2px}
.msg.pend{opacity:.55}
.dsep{align-self:center;font-size:12px;color:var(--mute);margin:10px 0 4px}
.chin{position:fixed;left:50%;transform:translateX(-50%);bottom:0;width:min(100%,494px);padding:8px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(238,240,234,.92);-webkit-backdrop-filter:blur(20px);backdrop-filter:blur(20px)}
.quick{display:flex;gap:6px;overflow-x:auto;padding-bottom:8px;-webkit-overflow-scrolling:touch}.quick button{flex:none;min-height:34px;padding:0 12px;border-radius:99px;background:var(--soft);font-size:13px;font-weight:500}
.chrow{display:flex;gap:8px;align-items:flex-end}.chrow textarea{flex:1;font:inherit;font-size:16px;border:0;border-radius:20px;padding:11px 14px;background:#fff;resize:none;max-height:140px}
.chrow .btn{min-height:44px}
/* friends */""")

P.write_text(s)
print('ok', len(s))
