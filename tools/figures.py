#!/usr/bin/env python3
# Draws the two inline SVG figures of index.html and writes them between
# the <!-- fig:NAME --> and <!-- /fig:NAME --> markers:
#
#   sky   a drawing of how astro:background samples the sky (a grid of
#         cells, the bright ones over a nebula left out). A drawing to
#         explain the method, not a result of the filter.
#   ghs   stretch curves of astro:stretch, computed with the repository's
#         own independent implementation of the published equations
#         (tests/stretch-reference.py), which the operation matches to
#         under 1e-6.
#
#   python3 -I tools/figures.py <gegl-astro source folder> index.html
#
# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import math
import random
import re
import sys

src, page = sys.argv[1], sys.argv[2]

spec = importlib.util.spec_from_file_location(
    'stretch_reference', src + '/tests/stretch-reference.py')
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)


def sky():
    W, H, cell = 960, 300, 60          # 16 cells along the long side
    rnd = random.Random(1801)          # fixed, so the drawing never changes
    neb = (650, 130, 150, 85)          # a nebula: centre and half axes
    out = ['<svg class="fig-sky" viewBox="0 0 %d %d" role="img" '
           'aria-labelledby="sky-t">' % (W, H),
           '<title id="sky-t">A drawing of the sample grid: 16 cells along '
           'the long side, the cells over a bright nebula crossed out</title>',
           '<defs><linearGradient id="glow" x1="0" y1="0" x2="1" y2="1">'
           '<stop offset="0" class="glow0"/><stop offset="1" class="glow1"/>'
           '</linearGradient>'
           '<radialGradient id="neb"><stop offset="0" class="neb0"/>'
           '<stop offset="1" class="neb1"/></radialGradient></defs>',
           '<rect width="%d" height="%d" fill="url(#glow)"/>' % (W, H),
           '<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="url(#neb)"/>'
           % neb]
    for _ in range(320):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        r = 0.6 + 2.2 * rnd.random() ** 6
        out.append('<circle class="star" cx="%.1f" cy="%.1f" r="%.2f"/>'
                   % (x, y, r))
    for gx in range(0, W + 1, cell):
        out.append('<line class="grid" x1="%d" y1="0" x2="%d" y2="%d"/>'
                   % (gx, gx, H))
    for gy in range(0, H + 1, cell):
        out.append('<line class="grid" x1="0" y1="%d" x2="%d" y2="%d"/>'
                   % (gy, W, gy))
    cx, cy, rx, ry = neb
    for i in range(W // cell):
        for j in range(H // cell):
            mx, my = i * cell + cell / 2, j * cell + cell / 2
            if ((mx - cx) / rx) ** 2 + ((my - cy) / ry) ** 2 < 0.8:
                a, b = i * cell + 14, j * cell + 14
                c, d = a + cell - 28, b + cell - 28
                out.append('<path class="cross" d="M%d %dL%d %dM%d %dL%d %d"/>'
                           % (a, b, c, d, c, b, a, d))
            else:
                out.append('<circle class="sample" cx="%d" cy="%d" r="2.2"/>'
                           % (mx, my))
    out.append('</svg>')
    return '\n'.join(out)


def ghs():
    S, pad = 320, 34
    curves = [
        ('ghs', 'GHS: stretch 4, b 2, SP 0.05',
         lambda x: ref.ghs(x, 2.0, 4.0, 0.0, 0.05, 1.0)),
        ('asinh', 'arcsinh: strength 50',
         lambda x: math.asinh(50 * x) / math.asinh(50)),
    ]

    def px(x, y):
        return pad + x * S, pad + (1 - y) * S

    out = ['<svg class="fig-ghs" viewBox="0 0 %d %d" role="img" '
           'aria-labelledby="ghs-t">' % (S + 2 * pad, S + 2 * pad),
           '<title id="ghs-t">Two stretch curves of astro:stretch, input '
           'brightness across, output up: a generalised hyperbolic stretch '
           'and an arcsinh stretch, both far above the straight line of no '
           'change</title>']
    for k in range(11):
        t = k / 10
        x0, y0 = px(t, 0)
        x1, y1 = px(t, 1)
        out.append('<line class="grat" x1="%.1f" y1="%.1f" x2="%.1f" '
                   'y2="%.1f"/>' % (x0, y0, x1, y1))
        x0, y0 = px(0, t)
        x1, y1 = px(1, t)
        out.append('<line class="grat" x1="%.1f" y1="%.1f" x2="%.1f" '
                   'y2="%.1f"/>' % (x0, y0, x1, y1))
    a, b = px(0, 0)
    c, d = px(1, 1)
    out.append('<rect class="frame" x="%.1f" y="%.1f" width="%d" '
               'height="%d"/>' % (a, d, S, S))
    out.append('<line class="ident" x1="%.1f" y1="%.1f" x2="%.1f" '
               'y2="%.1f"/>' % (a, b, c, d))
    for cls, label, f in curves:
        pts = []
        n = 400
        for k in range(n + 1):
            x = (k / n) ** 2          # denser near 0, where the curves bend
            pts.append('%.2f,%.2f' % px(x, f(x)))
        out.append('<polyline class="%s" points="%s"/>' % (cls, ' '.join(pts)))
    out.append('<text class="ax" x="%.1f" y="%.1f">0</text>' % (a - 14, b + 14))
    out.append('<text class="ax" x="%.1f" y="%.1f">1</text>' % (c - 4, b + 16))
    out.append('<text class="ax" x="%.1f" y="%.1f">1</text>' % (a - 14, d + 5))
    out.append('<text class="ax" x="%.1f" y="%.1f">in</text>'
               % (pad + S / 2 - 6, b + 20))
    out.append('<text class="ax" x="%.1f" y="%.1f">out</text>'
               % (a - 30, pad + S / 2))
    lx, ly = px(0.28, 0.24)
    for i, (cls, label, f) in enumerate(curves):
        y = ly + i * 20
        out.append('<line class="%s" x1="%.1f" y1="%.1f" x2="%.1f" '
                   'y2="%.1f"/>' % (cls, lx, y - 4, lx + 24, y - 4))
        out.append('<text class="key" x="%.1f" y="%.1f">%s</text>'
                   % (lx + 32, y, label))
    y = ly + 2 * 20
    out.append('<line class="ident" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'
               % (lx, y - 4, lx + 24, y - 4))
    out.append('<text class="key" x="%.1f" y="%.1f">no change</text>'
               % (lx + 32, y))
    out.append('</svg>')
    return '\n'.join(out)


html = open(page, encoding='utf-8').read()
for name, fn in (('sky', sky), ('ghs', ghs)):
    pat = re.compile(r'(<!-- fig:%s -->).*?(<!-- /fig:%s -->)' % (name, name),
                     re.S)
    if not pat.search(html):
        sys.exit('no markers for %s in %s' % (name, page))
    svg = fn()
    html = pat.sub(lambda m: m.group(1) + '\n' + svg + '\n' + m.group(2), html)
open(page, 'w', encoding='utf-8').write(html)
