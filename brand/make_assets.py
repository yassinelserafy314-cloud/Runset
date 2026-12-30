import sys, os, json, subprocess, shutil, glob
sys.path.insert(0, '/home/claude/logo/kit')
from geom import *
from PIL import Image
OUT = '/home/claude/logo/kit/runset-brand-kit'
INK, LIME, PAPER = '#0e0f0c', '#c8ee27', '#f4f5f0'
ICON_SCALE = float(os.environ.get('ICON_SCALE', '0.88'))
def mk(p): os.makedirs(p, exist_ok=True); return p
def png(svgp, outp, w=None, h=None, bg=None):
    mk(os.path.dirname(outp)); a = ['rsvg-convert']
    if w: a += ['-w', str(w)]
    if h: a += ['-h', str(h)]
    if bg: a += ['-b', bg]
    subprocess.run(a + ['-o', outp, svgp], check=True); return outp
def rgb(p):
    im = Image.open(p); bg = Image.new('RGB', im.size, INK); bg.paste(im, mask=im.convert('RGBA').split()[3]); bg.save(p)
lf = lean()
def m(scale=ICON_SCALE, sw=SW, small=False, fg=LIME, dimc='#3d4713', dim_op=None):
    o = 128 * (1 - scale)
    f = lambda p: (lf(p)[0] * scale + o, p[1] * scale + o)
    dim = dim_path(sw=sw).d(f); lime = lime_path(sw=sw).d(f)
    da = f' fill-opacity="{dim_op}"' if dim_op else ''
    return f'<path d="{dim}" fill="{dimc}"{da}/><path d="{lime}" fill="{fg}"/>', dim, lime
def doc(body, size=1024, title='Runset'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="{size}" height="{size}"><title>{title}</title>{body}</svg>\n'
ios = mk(f'{OUT}/app-icon/ios'); lay = mk(f'{ios}/icon-composer-layers')
body, dim, lime = m()
sq = f'<rect width="256" height="256" fill="{INK}"/>'
open(f'{ios}/AppIcon-default.svg', 'w').write(doc(sq + body, title='Runset app icon'))
png(f'{ios}/AppIcon-default.svg', f'{ios}/AppIcon-1024.png', 1024); rgb(f'{ios}/AppIcon-1024.png')
# dark: same art, transparent background (the system supplies the dark backdrop)
b2, _, _ = m(dimc=LIME, dim_op=0.25)
open(f'{ios}/AppIcon-dark.svg', 'w').write(doc(b2, title='Runset app icon, dark'))
png(f'{ios}/AppIcon-dark.svg', f'{ios}/AppIcon-dark-1024.png', 1024)
# tinted: grayscale on black, fully opaque
b3, _, _ = m(fg='#ffffff', dimc='#4d4d4d')
open(f'{ios}/AppIcon-tinted.svg', 'w').write(doc('<rect width="256" height="256" fill="#000000"/>' + b3, title='Runset app icon, tinted'))
png(f'{ios}/AppIcon-tinted.svg', f'{ios}/AppIcon-tinted-1024.png', 1024)
im = Image.open(f'{ios}/AppIcon-tinted-1024.png').convert('L'); im.save(f'{ios}/AppIcon-tinted-1024.png')
json.dump({"images": [
    {"filename": "AppIcon-1024.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"},
    {"appearances": [{"appearance": "luminosity", "value": "dark"}], "filename": "AppIcon-dark-1024.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"},
    {"appearances": [{"appearance": "luminosity", "value": "tinted"}], "filename": "AppIcon-tinted-1024.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}],
    "info": {"author": "xcode", "version": 1}}, open(f'{ios}/Contents.json', 'w'), indent=2)
# Icon Composer: square, unmasked 1024 layers, opaque artwork; opacity and background are set inside Icon Composer
open(f'{lay}/1-lap-to-go.svg', 'w').write(doc(f'<path d="{dim}" fill="{LIME}"/>', title='Layer 1: lap still to go (the r)'))
open(f'{lay}/2-lap-done.svg', 'w').write(doc(f'<path d="{lime}" fill="{LIME}"/>', title='Layer 2: lap done'))
open(f'{lay}/0-background.svg', 'w').write(doc(sq, title='Background (optional: Icon Composer can set this solid colour itself)'))
# ---------- web icons, small-size cut for 16-48 px
web = mk(f'{OUT}/web')
def rr_tile(body, rx=56): return f'<rect width="256" height="256" rx="{rx}" fill="{INK}"/>' + body
small, _, _ = m(scale=1.0, sw=42, dimc='#5a6a1a')
open(f'{web}/favicon.svg', 'w').write(doc(rr_tile(small), 256, 'Runset'))
for s in (16, 32, 48): png(f'{web}/favicon.svg', f'{web}/favicon-{s}.png', s)
Image.open(f'{web}/favicon-48.png').save(f'{web}/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)],
    append_images=[Image.open(f'{web}/favicon-16.png'), Image.open(f'{web}/favicon-32.png')])
full, _, _ = m(scale=0.86)
open(f'{web}/icon-full.svg', 'w').write(doc(sq + full, 512, 'Runset'))
png(f'{web}/icon-full.svg', f'{web}/apple-touch-icon.png', 180); rgb(f'{web}/apple-touch-icon.png')
png(f'{web}/icon-full.svg', f'{web}/icon-192.png', 192); png(f'{web}/icon-full.svg', f'{web}/icon-512.png', 512)
mask, _, _ = m(scale=0.72)
open(f'{web}/icon-maskable.svg', 'w').write(doc(sq + mask, 512, 'Runset'))
png(f'{web}/icon-maskable.svg', f'{web}/maskable-512.png', 512)
os.remove(f'{web}/icon-full.svg'); os.remove(f'{web}/icon-maskable.svg')
json.dump({"name": "Runset", "short_name": "Runset", "theme_color": INK, "background_color": INK, "display": "standalone",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                     {"src": "maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
          open(f'{web}/site.webmanifest', 'w'), indent=2)
open(f'{web}/head-snippet.html', 'w').write('''<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0e0f0c">
''')
# ---------- social
soc = mk(f'{OUT}/social')
av, _, _ = m(scale=0.8)
open(f'{soc}/avatar.svg', 'w').write(doc(sq + av, 1024, 'Runset'))
png(f'{soc}/avatar.svg', f'{soc}/avatar-1024.png', 1024); rgb(f'{soc}/avatar-1024.png'); os.remove(f'{soc}/avatar.svg')
spec = json.load(open('/home/claude/logo/kit/spec.json'))
lk = open(f'{OUT}/logo/lockup-horizontal/runset-lockup-horizontal-dark.svg').read()
inner = lk.split('</title>', 1)[1].rsplit('</svg>', 1)[0]
HW, HH = spec['HW'], spec['HH']; s = 720 / HW
og = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630"><rect width="1200" height="630" fill="{INK}"/>'
      f'<g transform="translate({(1200 - HW * s) / 2:.2f} {(630 - HH * s) / 2:.2f}) scale({s:.4f})">{inner}</g></svg>')
open(f'{soc}/og-image.svg', 'w').write(og); png(f'{soc}/og-image.svg', f'{soc}/og-image-1200x630.png', 1200); rgb(f'{soc}/og-image-1200x630.png'); os.remove(f'{soc}/og-image.svg')
# ---------- PNG exports of every logo master
for f in glob.glob(f'{OUT}/logo/*/*.svg'):
    rel = os.path.relpath(f, f'{OUT}/logo'); base = os.path.join(f'{OUT}/logo-png', rel[:-4])
    png(f, base + '-1x.png', h=240 if 'stacked' not in f else 480)
    png(f, base + '-4x.png', h=960 if 'stacked' not in f else 1920)
print('assets ok')
