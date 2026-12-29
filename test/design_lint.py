"""Checks index.html against DESIGN.md: font sizes only from the eight type tokens, and no grey or lime text colours
written as hex (use --mute, --ink2 or --limeink). Exits 1 and lists each problem when a rule is broken."""
import re, sys
s = open('index.html').read()
bad = []
for m in re.finditer(r'font(?:-size)?:[^;}"\'`]*?(\d+(?:\.\d+)?)(rem|px|em)\b', s):
    ctx = s[max(0, m.start() - 80):m.end()]
    if m.group(2) == 'px' and float(m.group(1)) < 6:   # labels inside the scaled body-map SVG
        continue
    if 'line-height' in ctx[-30:] or '/' in m.group(0).split(':', 1)[1].split(m.group(1))[0]:
        continue
    bad.append('font size %s%s near: %s' % (m.group(1), m.group(2), ctx[-70:].replace('\n', ' ')))
def lum(h):
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b), (r, g, b)
for fname in ['index.html', 'src/rs.js']:
    t = open(fname).read()
    for m in re.finditer(r'(?<![-\w])color:#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b', t):
        sel = t[t.rfind('}', 0, m.start()) + 1:m.start()]
        if '[data-theme=dark]' in sel:      # dark-only rules pick their own values
            continue
        L, (r, g, b) = lum(m.group(1).lower())
        grey = max(r, g, b) - min(r, g, b) <= 0.09 and 0.03 < L < 0.45
        olive = g > r > b and 0.25 < g < 0.6
        if grey or olive:
            bad.append('%s: hex text colour #%s, use --ink2, --mute or --limeink (%s)' % (fname, m.group(1), sel.strip()[-50:]))
print('design lint:', 'ok' if not bad else '%d problems' % len(bad))
for b in bad[:40]:
    print(' -', b)
sys.exit(1 if bad else 0)
