"""Exact geometry for the Runset mark (S) and wordmark (W3). Arcs become cubic Beziers, then the 12 degree lean
is applied to the control points, so every master is plain filled paths with no transforms, strokes or alpha hex."""
import math
T12 = math.tan(math.radians(12))
# ---- mark S on a 256 grid: lap 176 x 104 centreline, stroke 34, lime from the top centre, clockwise, 70 % of the lap
W, H, SW, FRAC = 176, 104, 34, 0.70
R = H / 2; X0, Y0 = 128 - W / 2, 128 - H / 2
CL, CR, CY = X0 + R, X0 + W - R, 128           # left/right bend centres
RO, RI, RC = R + SW / 2, R - SW / 2, SW / 2       # outer, inner, cap radius
P = 2 * (W - 2 * R) + 2 * math.pi * R
def end_angle(frac=FRAC):
    s = frac * P - ((CR - 128) + math.pi * R + (CR - CL))   # distance travelled into the left bend from its bottom
    return 90 + math.degrees(s / R)
class Path:
    def __init__(s): s.segs = []; s.cur = None
    def M(s, x, y): s.segs.append(('M', [(x, y)])); s.cur = (x, y); return s
    def L(s, x, y): s.segs.append(('L', [(x, y)])); s.cur = (x, y); return s
    def arc(s, cx, cy, r, a0, a1):
        a0r, a1r = math.radians(a0), math.radians(a1); n = max(1, math.ceil(abs(a1 - a0) / 90 - 1e-9)); d = (a1r - a0r) / n
        k = 4 / 3 * math.tan(d / 4)
        for i in range(n):
            t0 = a0r + i * d; t1 = t0 + d
            p0 = (cx + r * math.cos(t0), cy + r * math.sin(t0)); p3 = (cx + r * math.cos(t1), cy + r * math.sin(t1))
            p1 = (p0[0] - k * r * math.sin(t0), p0[1] + k * r * math.cos(t0)); p2 = (p3[0] + k * r * math.sin(t1), p3[1] - k * r * math.cos(t1))
            s.segs.append(('C', [p1, p2, p3]))
        s.cur = p3; return s
    def Z(s): s.segs.append(('Z', [])); return s
    def d(s, xf=lambda p: p, nd=2):
        out = []
        for c, pts in s.segs:
            out.append(c + ' '.join(f'{round(x, nd):g} {round(y, nd):g}' for x, y in (xf(p) for p in pts)))
        return ''.join(out)
def lean(cy=128):
    return lambda p: (p[0] + T12 * (cy - p[1]), p[1])
def pt(c, r, a): return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
def lime_path(frac=FRAC, sw=SW):
    ro, ri, rc = R + sw / 2, R - sw / 2, sw / 2; aE = end_angle(frac); E = pt((CL, CY), R, aE)
    p = Path().M(128, CY - R - sw / 2).L(CR, CY - R - sw / 2).arc(CR, CY, ro, -90, 90).L(CL, CY + ro)
    p.arc(CL, CY, ro, 90, aE).arc(E[0], E[1], rc, aE, aE + 180).arc(CL, CY, ri, aE, 90)
    p.L(CR, CY + ri).arc(CR, CY, ri, 90, -90).L(128, CY - ri).arc(128, CY - R, rc, 90, 270).Z()
    return p
def dim_path(frac=FRAC, sw=SW):
    ro, ri, rc = R + sw / 2, R - sw / 2, sw / 2; aE = end_angle(frac); E = pt((CL, CY), R, aE)
    a = pt((CL, CY), ro, aE)
    p = Path().M(*a).arc(CL, CY, ro, aE, 270).L(128, CY - ro).arc(128, CY - R, rc, 270, 90).L(CL, CY - ri)
    p.arc(CL, CY, ri, 270, aE).arc(E[0], E[1], rc, aE + 180, aE).Z()
    return p
def lane_path(frac=FRAC, w=10):
    """Strict one-colour version of the r: a thin lane line on the centreline, ends hidden under the lime caps."""
    aE = end_angle(frac); ro, ri = R + w / 2, R - w / 2
    p = Path().M(*pt((CL, CY), ro, aE)).arc(CL, CY, ro, aE, 270).L(128, CY - ro).L(128, CY - ri).L(CL, CY - ri)
    p.arc(CL, CY, ri, 270, aE).Z()
    return p
def mark_bounds(sw=SW):
    ro = R + sw / 2
    # the lean moves the top right and the bottom left; extremes of the leaned bends
    xr = CR + ro / math.cos(math.radians(12)); xl = CL - ro / math.cos(math.radians(12))
    return xl, CY - ro, xr, CY + ro
def lane_gap_path(frac=FRAC, w=10, gap=9, sw=SW):
    """One-colour r: a thin lane line, separated from the lime by a small gap at each end, round ends."""
    aE = end_angle(frac); ro, ri, rw = R + w / 2, R - w / 2, w / 2
    rc = sw / 2; a0 = aE + math.degrees((rc + gap + rw) / R); xe = 128 - rc - gap - rw
    c0 = pt((CL, CY), R, a0)
    p = Path().M(*pt((CL, CY), ro, a0)).arc(CL, CY, ro, a0, 270).L(xe, CY - ro).arc(xe, CY - R, rw, 270, 450)
    p.L(CL, CY - ri).arc(CL, CY, ri, 270, a0).arc(c0[0], c0[1], rw, a0 + 180, a0 + 360).Z()
    return p

# ---- wordmark W3: Archivo Wide 800 outlines + the logo r, leaning 12 degrees about the baseline
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
FONT = '/tmp/logo/archivo-wide800.ttf'
def logo_r_path(Ro=270, Ri=100, arm_end=460, stem=185, armw=155, xh=540, left=65):
    cxo = left + Ro; xi = left + stem; ti = xh - armw; cxi = xi + Ri
    p = Path().M(left, 0).L(left, -(xh - Ro)).arc(cxo, -(xh - Ro), Ro, 180, 270).L(arm_end, -xh).L(arm_end, -ti).L(cxi, -ti)
    p.arc(cxi, -(ti - Ri), Ri, 270, 180).L(xi, 0).Z()
    return p
def word_paths(size=118, x0=0, base=160, leaning=True, text='runset', track=0):
    f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f['head'].unitsPerEm
    sc = size / upm; k = T12 * sc if leaning else 0; x = x0; out = []
    for i, ch in enumerate(text):
        g = gs[cmap[ord(ch)]]
        if ch == 'r' and i == 0:
            xx = x
            d = logo_r_path().d(lambda p, xx=xx: (xx + sc * p[0] - k * p[1], base + sc * p[1]))
        else:
            pen = SVGPathPen(gs, ntos=lambda v: f'{round(v, 2):g}'); g.draw(TransformPen(pen, (sc, 0, k, -sc, x, base))); d = pen.getCommands()
        out.append(d); x += g.width * sc + track
    return out, x
