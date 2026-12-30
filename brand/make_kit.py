import sys, os, json, math, subprocess, shutil
sys.path.insert(0, '/home/claude/logo/kit')
from geom import *
OUT = '/home/claude/logo/kit/runset-brand-kit'
INK, LIME, PAPER, WHITE, BLACK, OLIVE = '#0e0f0c', '#c8ee27', '#f4f5f0', '#ffffff', '#000000', '#3f5200'
DIM_ON_INK, DIM_ON_PAPER = '#3d4713', '#bbbcb7'   # lime at 25 % on ink, ink at 25 % on paper, as solid colours
SC = 118 / 1000; G = 42
def mk(p): os.makedirs(p, exist_ok=True); return p
def svgdoc(body, x, y, w, h, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:g} {y:g} {w:g} {h:g}" width="{w:g}" height="{h:g}">'
            f'<title>{title}</title>{body}</svg>\n')
def r2(v): return round(v, 2)
# ---------- mark geometry, moved so the mark's box starts at 0,0
xl, yt, xr, yb = mark_bounds()
def mark_body(kind, dx=0, dy=0, s=1.0):
    f = lambda p: ((lean()(p)[0] - xl) * s + dx, (p[1] - yt) * s + dy)
    lime = lime_path().d(f); dim = dim_path().d(f); lane = lane_gap_path(w=12, gap=10).d(f)
    if kind == 'dark':   return f'<path d="{dim}" fill="{DIM_ON_INK}"/><path d="{lime}" fill="{LIME}"/>'
    if kind == 'light':  return f'<path d="{dim}" fill="{DIM_ON_PAPER}"/><path d="{lime}" fill="{INK}"/>'
    if kind == 'dark-alpha':  return f'<path d="{dim}" fill="{LIME}" fill-opacity="0.25"/><path d="{lime}" fill="{LIME}"/>'
    if kind == 'light-alpha': return f'<path d="{dim}" fill="{INK}" fill-opacity="0.25"/><path d="{lime}" fill="{INK}"/>'
    col = {'black': BLACK, 'white': WHITE, 'lime': LIME, 'ink': INK}[kind]
    return f'<path d="{lane}" fill="{col}"/><path d="{lime}" fill="{col}"/>'
MW, MH = xr - xl, yb - yt            # 213.08 x 138
# ---------- wordmark: x-height centre on the mark's centre line, gap 1.25 x stroke
XH = 540 * SC
def word_body(color, dx=0, dy=0, s=1.0):
    # place word so its baseline is at y = 0 and its r's stem foot at x = 0, then scale/move
    paths, xe = word_paths(x0=-SC * 65, base=0)
    out = ''
    for d in paths:
        out += f'<path d="{d}" fill="{color}"/>'
    wbox = (xe - (-SC * 65)) + T12 * 690 * SC
    return f'<g transform="translate({dx:g} {dy:g}) scale({s:g})">{out}</g>', wbox
def word_bake(color, dx, dy, s=1.0):
    """Same as word_body but with the move and scale baked into the path coordinates."""
    f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap()
    sc = SC * s; k = T12 * sc; x = dx - 65 * sc; out = ''; text = 'runset'
    for i, ch in enumerate(text):
        g = gs[cmap[ord(ch)]]
        if i == 0:
            xx = x; d = logo_r_path().d(lambda p, xx=xx: (xx + sc * p[0] - k * p[1], dy + sc * p[1]))
        else:
            pen = SVGPathPen(gs, ntos=lambda v: f'{round(v, 2):g}'); g.draw(TransformPen(pen, (sc, 0, k, -sc, x, dy))); d = pen.getCommands()
        out += f'<path d="{d}" fill="{color}"/>'; x += g.width * sc
    return out
# word extents at scale 1 with r foot at x=0, baseline 0
_, XE = word_paths(x0=-SC * 65, base=0)
from fontTools.pens.boundsPen import BoundsPen
def _word_right():
    f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap(); x = -65 * SC; mx = 0
    for ch in 'runset':
        g = gs[cmap[ord(ch)]]
        if ch != 'r':
            bp = BoundsPen(gs); g.draw(TransformPen(bp, (SC, 0, T12 * SC, -SC, x, 0)))
            if bp.bounds: mx = max(mx, bp.bounds[2])
        x += g.width * SC
    return mx
WORD_W = _word_right()                    # exact right edge, lean included
WORD_TOP = 690 * SC                       # t ascender above the baseline
WORD_DESC = 12 * SC                       # overshoot below the baseline
COL = {'light': (INK, 'light'), 'dark': (PAPER, 'dark'), 'black': (BLACK, 'black'), 'white': (WHITE, 'white'), 'lime-on-ink': (LIME, 'lime')}
BG = {'light': None, 'dark': INK, 'black': None, 'white': None, 'lime-on-ink': INK}
def bgrect(v, x, y, w, h): return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{BG[v]}"/>' if BG[v] else ''
files = []
def save(rel, s):
    p = os.path.join(OUT, rel); mk(os.path.dirname(p)); open(p, 'w').write(s); files.append(p); return p
# ---------- 1. mark
for v, kind in (('dark', 'dark'), ('light', 'light'), ('black', 'black'), ('white', 'white'), ('lime-on-ink', 'lime')):
    pad = 0
    save(f'logo/mark/runset-mark-{v}.svg', svgdoc(bgrect(v, 0, 0, r2(MW), MH) + mark_body(kind), 0, 0, r2(MW), MH, f'Runset mark, {v}'))
save('logo/mark/runset-mark-dark-transparent.svg', svgdoc(mark_body('dark-alpha'), 0, 0, r2(MW), MH, 'Runset mark for dark backgrounds, see-through r'))
save('logo/mark/runset-mark-light-transparent.svg', svgdoc(mark_body('light-alpha'), 0, 0, r2(MW), MH, 'Runset mark for light backgrounds, see-through r'))
# ---------- 2. wordmark (word only)
for v in ('light', 'dark', 'black', 'white', 'lime-on-ink'):
    col = COL[v][0]; h = WORD_TOP + WORD_DESC; w = r2(WORD_W)
    body = bgrect(v, 0, 0, w, r2(h)) + word_bake(col, 0, WORD_TOP)
    save(f'logo/wordmark/runset-wordmark-{v}.svg', svgdoc(body, 0, 0, w, r2(h), f'Runset wordmark, {v}'))
# ---------- 3. horizontal lockup: mark height 138, word x-height centred on the mark, gap 1.25 x stroke
# mark right edge at the centre line is CR+RO (unleaned at y=128); word r stem at mid x-height leans right by T12*XH/2
mark_right_mid = (CR + RO) - xl
word_x = mark_right_mid + G - T12 * XH / 2          # where the r foot goes
base_y = (128 - yt) + XH / 2
HW = r2(word_x + WORD_W); HH = MH
for v, (col, kind) in COL.items():
    body = bgrect(v, 0, 0, HW, HH) + mark_body(kind) + word_bake(col, word_x, base_y)
    save(f'logo/lockup-horizontal/runset-lockup-horizontal-{v}.svg', svgdoc(body, 0, 0, HW, HH, f'Runset logo, horizontal, {v}'))
# ---------- 4. stacked lockup: mark centred over the word, gap = stroke between the mark and the x-height
ms = 1.5                                   # mark a little bigger over the word
sw_ = r2(max(WORD_W, MW * ms)); mx = (sw_ - MW * ms) / 2 - 4
wy = MH * ms + SW + XH                     # baseline of the word
wx = (sw_ - WORD_W) / 2
SH = r2(wy + WORD_DESC)
for v, (col, kind) in COL.items():
    body = bgrect(v, 0, 0, sw_, SH) + mark_body(kind, mx, 0, ms) + word_bake(col, wx, wy)
    save(f'logo/lockup-stacked/runset-lockup-stacked-{v}.svg', svgdoc(body, 0, 0, sw_, SH, f'Runset logo, stacked, {v}'))
json.dump(dict(MW=MW, MH=MH, HW=HW, HH=HH, SW_=sw_, SH=SH, WORD_W=WORD_W, XH=XH, word_x=word_x, base_y=base_y), open('/home/claude/logo/kit/spec.json', 'w'), indent=1)
print(len(files), 'svgs'); print(json.load(open('/home/claude/logo/kit/spec.json')))
