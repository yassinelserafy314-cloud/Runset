import re
p='index.html'; s=open(p).read()
def rep(old,new):
    global s
    assert s.count(old)==1,(old[:60],s.count(old)); s=s.replace(old,new)

# ---- CSS: drop the old bubble rules, add the new ones
lines=[l for l in s.split('\n') if not (l.startswith('#coachfab') or l.startswith('@keyframes fabpop') or l.startswith('body.kb #coachfab'))]
s='\n'.join(lines)
rep("body.inchat nav.tabs{display:none}","""body.inchat nav.tabs{display:none}
#coachfab{position:fixed;left:0;top:0;z-index:6;width:64px;height:64px;display:block;text-decoration:none;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;will-change:transform;opacity:0;--dir:1}
#coachfab.rdy{opacity:1;transition:opacity .3s}#coachfab[hidden]{display:none}
#coachfab .in{position:absolute;inset:0;border-radius:50%;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.72);-webkit-backdrop-filter:blur(24px) saturate(2);backdrop-filter:blur(24px) saturate(2);border:1px solid rgba(255,255,255,.95);box-shadow:inset 0 1px 0 #fff,0 14px 30px -10px rgba(0,0,0,.38);transition:transform .38s var(--spring),opacity .3s,background .4s}
#coachfab .in svg{width:32px;height:32px;fill:#16180c}
#coachfab.new .in{background:linear-gradient(150deg,#e4f77c,#bfe21a);border-color:#f4fcc4}
#coachfab.new .in::after{content:"";position:absolute;inset:-2px;border-radius:50%;border:2px solid rgba(190,226,26,.7);animation:fabring 2.6s ease-out infinite}
#coachfab.press .in{transform:scale(.9)}
#coachfab.peek .in{transform:translateX(calc(var(--dir) * 56%));opacity:.55}
#coachfab .nb{position:absolute;top:-3px;right:-3px;min-width:22px;height:22px;padding:0 6px;border-radius:99px;background:var(--orange);color:#fff;font:800 13px/22px system-ui,sans-serif;text-align:center;box-shadow:0 0 0 2.5px #fff;transition:opacity .3s}
#coachfab.peek .nb{opacity:0}
#coachfab .pv{position:absolute;top:50%;width:max-content;max-width:min(240px,62vw);padding:9px 14px 10px;border-radius:20px;background:rgba(255,255,255,.92);-webkit-backdrop-filter:blur(24px);backdrop-filter:blur(24px);border:1px solid rgba(255,255,255,.95);box-shadow:0 14px 34px -12px rgba(0,0,0,.35);font-size:14px;font-weight:700;line-height:1.25;color:#16180c;text-align:left;opacity:0;pointer-events:none;transform:translateY(-50%) scale(.92);transition:opacity .25s,transform .35s var(--spring)}
#coachfab.r .pv{right:74px;transform-origin:right center}#coachfab.l .pv{left:74px;transform-origin:left center}
#coachfab .pv.on{opacity:1;transform:translateY(-50%) scale(1);pointer-events:auto}
#coachfab .pv small{display:block;font-size:11px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#6d8a00;margin-bottom:1px}
body.kb #coachfab{display:none}
@keyframes fabring{0%{transform:scale(1);opacity:.9}70%,100%{transform:scale(1.35);opacity:0}}
@media (prefers-reduced-motion:reduce){#coachfab .in,#coachfab .pv{transition:none}#coachfab.new .in::after{animation:none}}""")

# ---- HTML
rep('<a id="coachfab" href="#coach" aria-label="Your AI coach" hidden>🐾<b class="nb" hidden></b></a>',
    '<a id="coachfab" class="r" href="#coach" aria-label="Your AI coach" hidden><span class="in" aria-hidden="true"><svg viewBox="0 0 24 24"><ellipse cx="12" cy="16.2" rx="4.6" ry="3.9"/><circle cx="5.6" cy="11.2" r="2.1"/><circle cx="9.4" cy="6.6" r="2.1"/><circle cx="14.6" cy="6.6" r="2.1"/><circle cx="18.4" cy="11.2" r="2.1"/></svg></span><b class="nb" hidden></b><span class="pv" role="status"></span></a>')

# ---- JS: replace fabUpdate
a=s.index("function fabUpdate(){")
b=s.index("setInterval(()=>{if(!document.hidden&&aiOn()&&myId())loadCoach(true)},120000);")
s=s[:a]+"""function fabUpdate(){const f=document.getElementById('coachfab');if(!f)return;
  const show=!!myId()&&!['coach','intake','chat'].includes(S.view);f.hidden=!show;if(!show){FAB.hide&&FAB.hide();return}
  if(aiOn()&&CO.rows===null)loadCoach(false);
  const n=aiOn()?coachUnread():0,bd=f.querySelector('.nb');bd.hidden=!n;bd.textContent=n>9?'9+':String(n);
  f.classList.toggle('new',n>0);f.setAttribute('aria-label',n?'Your AI coach, '+n+' new':'Your AI coach');
  FAB.home&&FAB.home();
  if(n>FAB.lastN){const d=(CO.rows||[]).find(x=>!x.seen_at&&!x.undone_at);if(d&&FAB.preview)FAB.preview(d.title,n-1)}
  FAB.lastN=n}
const FAB={lastN:0};
"""+s[b:]

# ---- JS: replace the old scroll/drag block with the physics version
a=s.index("// The bubble slides aside while you scroll")
b=s.index("moved=false}},true)}",a)+len("moved=false}},true)}")
new=r"""// Coach bubble: drag it anywhere, it flicks to the nearest screen edge on a spring and remembers where it lives.
// It slides half out of the way while you scroll, shows a short preview when the coach has something new, and hides with the keyboard.
{const SZ=64,M=10,K=300,C=25;let side='r',fy=null,pos={x:-200,y:-200},vel={x:0,y:0},raf=0,drag=null,moved=false,scT=0,pvT=0,placed=false,inset=-1;
  const el=()=>document.getElementById('coachfab');
  const topInset=()=>{if(inset<0){const d=document.createElement('div');d.style.cssText='position:fixed;top:0;padding-top:env(safe-area-inset-top);visibility:hidden';document.body.appendChild(d);inset=d.offsetHeight;d.remove()}return inset};
  const lim=()=>{const tb=document.querySelector('nav.tabs'),t=tb?tb.getBoundingClientRect().top:0,tt=t>0?t:innerHeight-90;return{x0:M,x1:innerWidth-SZ-M,y0:topInset()+M,y1:Math.max(topInset()+M,tt-SZ-12)}};
  const apply=()=>{const f=el();if(!f)return;f.style.transform='translate3d('+pos.x+'px,'+pos.y+'px,0)';const r=pos.x+SZ/2>innerWidth/2;f.classList.toggle('r',r);f.classList.toggle('l',!r);f.style.setProperty('--dir',r?1:-1)};
  const target=()=>{const L=lim();return{x:side==='r'?L.x1:L.x0,y:fy==null?L.y1:L.y0+fy*(L.y1-L.y0)}};
  const reduce=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
  const stop=()=>{cancelAnimationFrame(raf);raf=0};
  const settle=()=>{stop();const T=target();if(reduce()){pos={...T};vel={x:0,y:0};apply();return}let last=performance.now();
    const step=now=>{const dt=Math.min(.033,(now-last)/1000);last=now;
      for(const k of ['x','y']){const a=-K*(pos[k]-T[k])-C*vel[k];vel[k]+=a*dt;pos[k]+=vel[k]*dt}
      apply();if(Math.abs(pos.x-T.x)<.4&&Math.abs(pos.y-T.y)<.4&&Math.abs(vel.x)<8&&Math.abs(vel.y)<8){pos={...T};vel={x:0,y:0};apply();raf=0;try{navigator.vibrate&&navigator.vibrate(6)}catch(e){}return}
      raf=requestAnimationFrame(step)};raf=requestAnimationFrame(step)};
  const load=()=>{try{const p=JSON.parse(localStorage.getItem('runset.fab')||'null');if(p&&(p.s==='l'||p.s==='r')){side=p.s;fy=typeof p.y==='number'?Math.min(1,Math.max(0,p.y)):null}}catch(e){}};
  const save=()=>{try{localStorage.setItem('runset.fab',JSON.stringify({s:side,y:fy}))}catch(e){}};
  FAB.home=()=>{const f=el();if(!f||f.hidden||placed)return;placed=true;load();pos={...target()};if(!reduce()&&side==='r'){pos.x=innerWidth+10}apply();f.classList.add('rdy');settle()};
  FAB.hide=()=>{placed=false;stop();const f=el();f&&f.classList.remove('rdy');FAB.unpreview()};
  FAB.preview=(title,more)=>{const f=el();if(!f||f.hidden||drag)return;const pv=f.querySelector('.pv');pv.innerHTML='<small>Your coach</small>'+esc(String(title||'').slice(0,80))+(more>0?' <span style="font-weight:600;color:#6b6f60">+'+more+' more</span>':'');pv.classList.add('on');clearTimeout(pvT);pvT=setTimeout(FAB.unpreview,6500)};
  FAB.unpreview=()=>{clearTimeout(pvT);const f=el();f&&f.querySelector('.pv').classList.remove('on')};
  addEventListener('scroll',()=>{const f=el();if(!f||drag)return;f.classList.add('peek');FAB.unpreview();clearTimeout(scT);scT=setTimeout(()=>f.classList.remove('peek'),700)},{passive:true});
  addEventListener('resize',()=>{if(placed){stop();pos={...target()};vel={x:0,y:0};apply()}});
  document.addEventListener('focusin',e=>{if(/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName))document.body.classList.add('kb')});
  document.addEventListener('focusout',()=>setTimeout(()=>{const a=document.activeElement;if(!a||!/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))document.body.classList.remove('kb')},50));
  document.addEventListener('pointerdown',e=>{const f=el();if(!f||!e.target.closest||!e.target.closest('#coachfab'))return;stop();vel={x:0,y:0};moved=false;FAB.unpreview();f.classList.add('press');try{f.setPointerCapture(e.pointerId)}catch(_){}
    drag={id:e.pointerId,sx:e.clientX,sy:e.clientY,px:pos.x,py:pos.y,h:[{t:performance.now(),x:e.clientX,y:e.clientY}]}});
  document.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;const dx=e.clientX-drag.sx,dy=e.clientY-drag.sy;if(!moved&&Math.hypot(dx,dy)<8)return;moved=true;const f=el();f.classList.remove('press');f.classList.remove('peek');
    pos.x=Math.min(innerWidth-SZ-4,Math.max(4,drag.px+dx));pos.y=Math.min(innerHeight-SZ-4,Math.max(topInset()+4,drag.py+dy));apply();
    const t=performance.now();drag.h.push({t,x:e.clientX,y:e.clientY});while(drag.h.length>2&&t-drag.h[0].t>100)drag.h.shift()});
  const end=e=>{if(!drag||e.pointerId!==drag.id)return;const f=el();f.classList.remove('press');const h=drag.h,a=h[0],b=h[h.length-1];drag=null;if(!moved)return;
    const dt=Math.max(.016,(b.t-a.t)/1000);let vx=(b.x-a.x)/dt,vy=(b.y-a.y)/dt;vx=Math.max(-4000,Math.min(4000,vx));vy=Math.max(-4000,Math.min(4000,vy));
    const proj=v=>v*0.499;const px=pos.x+proj(vx);side=px+SZ/2<innerWidth/2?'l':'r';
    const L=lim(),py=Math.min(L.y1,Math.max(L.y0,pos.y+proj(vy)*.5));fy=L.y1>L.y0?(py-L.y0)/(L.y1-L.y0):0;save();vel={x:vx,y:vy};settle()};
  document.addEventListener('pointerup',end);document.addEventListener('pointercancel',end);
  document.addEventListener('click',e=>{if(moved&&e.target.closest&&e.target.closest('#coachfab')){e.preventDefault();e.stopPropagation();moved=false}},true)}"""
s=s[:a]+new+s[b:]
open(p,'w').write(s); print('ok')
