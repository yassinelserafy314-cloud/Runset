p='index.html'; s=open(p).read()
def rep(old,new):
    global s
    assert s.count(old)==1,(old[:60],s.count(old)); s=s.replace(old,new)
# tab bar back to centered, full width
rep("nav.tabs{position:fixed;left:max(12px,calc(50% - 235px));bottom:calc(10px + env(safe-area-inset-bottom));width:calc(min(100% - 24px,470px) - 62px);",
    "nav.tabs{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(10px + env(safe-area-inset-bottom));width:min(calc(100% - 24px),470px);")
rep("@media (max-width:380px){nav.tabs a{font-size:10px}}\n","")
rep("font-weight:600;font-size:10.5px;transition:background .3s var(--out),color .3s}","font-weight:600;font-size:11px;transition:background .3s var(--out),color .3s}")
# bubble: just above the tab bar, right edge; slides aside while scrolling; draggable
rep("#coachfab{position:fixed;z-index:6;bottom:calc(16px + env(safe-area-inset-bottom));left:calc(max(12px,50% - 235px) + min(100% - 24px,470px) - 52px);width:52px;height:52px;",
    "#coachfab{position:fixed;z-index:6;bottom:calc(86px + env(safe-area-inset-bottom));right:max(12px,calc(50% - 235px));touch-action:none;-webkit-user-select:none;user-select:none;width:50px;height:50px;")
rep("transition:transform .25s var(--spring)}\n#coachfab:active{transform:scale(.93)}",
    "transition:transform .3s var(--spring),opacity .3s}\n#coachfab:active{transform:scale(.93)}#coachfab.peek{transform:translateX(62%);opacity:.55}#coachfab.drag{transition:none}\nbody.kb #coachfab{display:none}")
rep("calc(132px + env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left))}","calc(150px + env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left))}")
# behaviour
rep("setInterval(()=>{if(!document.hidden&&aiOn()&&myId())loadCoach(true)},120000);",
"""setInterval(()=>{if(!document.hidden&&aiOn()&&myId())loadCoach(true)},120000);
// The bubble slides aside while you scroll, hides when the keyboard is open, and can be dragged anywhere (remembered).
{const f=()=>document.getElementById('coachfab');let tm=0,drag=null,moved=false;
  window.addEventListener('scroll',()=>{const b=f();if(!b||drag)return;b.classList.add('peek');clearTimeout(tm);tm=setTimeout(()=>b.classList.remove('peek'),700)},{passive:true});
  document.addEventListener('focusin',e=>{if(/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName))document.body.classList.add('kb')});
  document.addEventListener('focusout',()=>setTimeout(()=>{const a=document.activeElement;if(!a||!/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))document.body.classList.remove('kb')},50));
  const place=(b,r,t)=>{const w=b.offsetWidth,h=b.offsetHeight;r=Math.min(Math.max(8,r),innerWidth-w-8);t=Math.min(Math.max(8,t),innerHeight-h-8);b.style.right=r+'px';b.style.bottom=t+'px';b.style.top='auto';b.style.left='auto';return [r,t]};
  const restore=()=>{const b=f();if(!b)return;try{const p=JSON.parse(localStorage.getItem('runset.fab')||'null');if(p&&p.r!=null)place(b,p.r,p.b)}catch(e){}};
  setTimeout(restore,0);
  document.addEventListener('pointerdown',e=>{const b=e.target.closest&&e.target.closest('#coachfab');if(!b)return;const rc=b.getBoundingClientRect();drag={x:e.clientX,y:e.clientY,r:innerWidth-rc.right,b:innerHeight-rc.bottom};moved=false});
  document.addEventListener('pointermove',e=>{if(!drag)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(!moved&&Math.hypot(dx,dy)<10)return;moved=true;const b=f();b.classList.add('drag');drag.pos=place(b,drag.r-dx,drag.b-dy)});
  document.addEventListener('pointerup',()=>{if(!drag)return;const b=f();b.classList.remove('drag');if(moved&&drag.pos)try{localStorage.setItem('runset.fab',JSON.stringify({r:drag.pos[0],b:drag.pos[1]}))}catch(e){}drag=null});
  document.addEventListener('click',e=>{if(moved&&e.target.closest&&e.target.closest('#coachfab')){e.preventDefault();e.stopPropagation();moved=false}},true)}""")
open(p,'w').write(s); print('ok')
