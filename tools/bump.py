# Stamp a new build id into index.html and version.json (run before every commit)
import pathlib,re,time
v=time.strftime('%Y%m%d%H%M%S')
p=pathlib.Path('index.html');s=p.read_text()
s=re.sub(r"const RS_BUILD='[^']*';","const RS_BUILD='%s';"%v,s) if "const RS_BUILD=" in s else s.replace("if('serviceWorker' in navigator){","const RS_BUILD='%s';\n/* update check: reload into the newest version when one is published */\nasync function checkUpdate(){try{const r=await fetch('version.json?t='+Date.now(),{cache:'no-store'});if(!r.ok)return;const j=await r.json();if(j.build&&j.build!==RS_BUILD&&!Object.values(S.dirty||{}).some(Boolean)){location.replace(location.pathname+'?v='+j.build+location.hash)}}catch(e){}}\ndocument.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')checkUpdate()});setTimeout(checkUpdate,3000);setInterval(checkUpdate,300000);\nif('serviceWorker' in navigator){"%v,1)
s=re.sub(r'src="src/(rs|health)\.js(\?v=\d+)?"',lambda m:'src="src/%s.js?v=%s"'%(m.group(1),v),s);s=re.sub(r'src="vendor/supabase\.js(\?v=\d+)?"','src="vendor/supabase.js?v=%s"'%v,s)
p.write_text(s);pathlib.Path('version.json').write_text('{"build":"%s"}\n'%v);print(v)
