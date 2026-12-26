"""The first world behind the page: the city of the year, its sky, his run over the roofs and the tram that explains it."""
from base64 import b64encode
from math import cos, sin, pi
from pathlib import Path
import random

from city import BONE, INK, RED, W, VX, back, city, f, poly, roofs
from lettering import width, word
from page import THEMES

KIT = Path(__file__).parent / 'kit'
DECK = 792                      # the tram runs here
DARK, DEEP, BLOOD = '#c4001a', '#96061a', '#5f0813'


def data(name):
    return 'data:image/webp;base64,' + b64encode((KIT / name).read_bytes()).decode()


def sign(text, x, base, size, anchor):
    """Letters of a roof sign: bone faces, ink sides, on a scaffold that comes up from behind the houses."""
    wide = width(text, size, 4)
    x0 = x - wide * {'start': 0, 'middle': .5, 'end': 1}[anchor]
    legs = [x0 + 10 + (wide - 20) * i / 6 for i in range(7)]
    out = [f'<path stroke="{INK}" stroke-width="4" fill="none" d="' + ''.join(f'M{f(a)} {base-20}V{base+210}' for a in legs)
           + ''.join(f'M{f(a)} {base+6}L{f(b)} {base+70}M{f(b)} {base+6}L{f(a)} {base+70}' for a, b in zip(legs, legs[1:]))
           + f'"/><path fill="{INK}" d="M{f(x0-12)} {base+2}h{f(wide+30)}v9h-{f(wide+30)}z"/><path fill="#4b4b50" d="M{f(x0-12)} {base+2}h{f(wide+30)}v3h-{f(wide+30)}z"/>']
    for i in range(9, 0, -1):
        out.append(word(text, x0 + i * 1.1, base - i * .7, size, INK if i > 1 else INK, track=4))
    out.append(word(text, x0, base, size, BONE, track=4, extra=f'stroke="{INK}" stroke-width="14" paint-order="stroke"'))
    return ''.join(out)


def bridge(x0, x1, deck, top):
    """The Bosphorus bridge, far off, one tone darker than the sky."""
    a, b = x0 + (x1 - x0) * .26, x0 + (x1 - x0) * .86
    out = [f'<path fill="{BLOOD}" d="M{f(x0)} {deck}H{f(x1)}v6H{f(x0)}z']
    for t in (a, b):
        out.append(f'M{f(t-9)} {deck+120}L{f(t-6)} {top}h4l1 {deck-top+120}zM{f(t+9)} {deck+120}L{f(t+6)} {top}h-4l-1 {deck-top+120}z')
        out += [f'M{f(t-7)} {top+q}h14v4h-14z' for q in (2, 34, 72, 112)]
    out.append('"/>')
    def sag(p, q, y0, y1, low, n=16):
        return [(p + (q - p) * i / n, y0 + (y1 - y0) * i / n + 4 * low * (i / n) * (1 - i / n)) for i in range(n + 1)]
    main, l, r = sag(a, b, top, top, deck - top - 8), sag(x0, a, deck - 2, top, 14), sag(b, x1, top, deck - 2, 8)
    out.append(f'<path fill="none" stroke="{BLOOD}" stroke-width="2.6" d="' + ''.join('M' + ' '.join(f'{f(x)} {f(y)}' for x, y in c) for c in (l, main, r)) + '"/>')
    out.append(f'<path fill="none" stroke="{BLOOD}" stroke-width="1" d="' + ''.join(f'M{f(x)} {f(y)}V{deck}' for c in (l, main) for x, y in c[1:-1]) + '"/>')
    return ''.join(out)


def far():
    """Hills with houses on the Istanbul side, flat land on the other. No windows: nobody worked there."""
    rng, out = random.Random(12), []
    for tone, base, high, step in ((DARK, 372, 60, 15), (DEEP, 420, 44, 19)):
        pts, x = [(-5, 640)], -5
        while x < W + 10:
            w = rng.uniform(.6, 1.4) * step
            hill = base - high * (.55 + .45 * cos(x / 118 + (0 if tone == DARK else 1.3))) - rng.uniform(0, 17)
            pts += [(x, hill), (x + w, hill)]
            if rng.random() < .13:
                pts += [(x + w, hill - 14), (x + w + 1.6, hill - 14), (x + w + 1.6, hill)]
            x += w + 1.6
        out.append(poly(pts + [(W + 20, 640)], tone))
    # A minaret pair and the slim round tower.
    for x, y, h in ((262, 356, 88), (318, 356, 88)):
        out.append(f'<path fill="{DEEP}" d="M{x-3} {y+60}V{y-h+22}l3 -22 3 22V{y+60}zM{x-5.5} {y-h+44}h11v4h-11z"/>')
    out.append(f'<path fill="{DEEP}" d="M266 {356+40}v-22a24 26 0 0 1 48 0v22z"/>')
    return ''.join(out)


def dawn(hot):
    """The sun stands behind the storey of the best day, as far as the torn page lets it."""
    if not hot:
        x, y, r = 505, 330, 96
    else:
        x, y, r = min(620, max(240, hot['x'])), min(330, hot['y'] - 26), 138
    rays = []
    for i in range(26):
        a, w = i * 2 * pi / 26 + .05, .058
        rays.append(poly([(x, y), (x + 900 * cos(a - w), y + 900 * sin(a - w)), (x + 900 * cos(a + w), y + 900 * sin(a + w))], '#d1001a'))
    def cloud(cx, cy, w):
        return f'M{f(cx-w)} {f(cy)}l{f(w*.7)} -5 {f(w*.5)} 2 {f(w*.8)} -1 -{f(w*.35)} 4 -{f(w*.6)} 1 -{f(w*.45)} 3z'
    cuts = f'<path fill="{RED}" d="{cloud(x-r*.72, y-r*.42, 58)}{cloud(x+r*.8, y-r*.2, 70)}{cloud(x-r*.62, y+r*.1, 44)}{cloud(x+r*.55, y-r*.62, 34)}"/>'
    return ''.join(rays) + f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{BONE}"/>' + cuts


def tram(unit):
    """Three cars, three lines: the whole key to the picture."""
    lines = ['A BUILDING IS A WEEK', 'A FLOOR IS A DAY', 'A LIGHT IS A CONTRIBUTION' if unit == 1 else f'A LIGHT IS {unit} CONTRIBUTIONS']
    size, pad, x, out = 30, 20, 26, []
    widths = [width(t, size) + pad * 2 for t in lines]
    k = 790 / (sum(widths) + 12)
    size, widths = size * k, [w * k for w in widths]
    y, h = DECK - 62, 56
    out.append(f'<path fill="none" stroke="{INK}" stroke-width="1.6" d="M0 {y-7}H846"/>')
    for i, (t, w) in enumerate(zip(lines, widths)):
        a, b = x, x + w
        l, r = (16 if i == 0 else 0), (16 if i == 2 else 0)
        out.append(f'<path fill="{BONE}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round" d="M{f(a+l)} {y}H{f(b-r)}L{f(b)} {y+h*.6:.0f}V{y+h}H{f(a)}V{y+h*.6:.0f}z"/>')
        out.append(f'<path fill="{INK}" d="M{f(a+8+l*.7)} {y+5}H{f(b-8-r*.7)}L{f(b-8)} {y+17}H{f(a+8)}z"/><path fill="{RED}" d="M{f(a+1)} {y+h-6}H{f(b-1)}v4H{f(a+1)}z"/>')
        out.append(f'<path stroke="#4b4b50" stroke-width="3" d="' + ''.join(f'M{f(q)} {y+16.5}l7 -11' for q in range(int(a + 24), int(b - 24), 21)) + '"/>')
        out.append(word(t, (a + b) / 2, y + h - 10.5, size, INK, 'middle'))
        x = b + 6
    out.append(f'<path fill="{INK}" d="M0 {DECK-6}H846V{DECK+6}H0z"/><path fill="#9d9b96" d="M0 {DECK-4}H846v3.4H0z"/><path fill="#4b4b50" d="M0 {DECK+1}H846v7H0z"/>')
    return ''.join(out)


def runner(rows):
    """One crossing of the middle roofs. The arcs come from the roofs of this year, so every gap is a real one."""
    tall, speed, fps = 86, 175, 13
    tops = roofs(rows)
    path, x = [], -60.0                     # (x, y, pose)
    step = speed / fps
    tops = [(-90, tops[0][0] + 6, tops[0][2])] + tops + [(W + 40, W + 200, tops[-1][2] + 60)]
    n, run = 0, 0
    for (a0, a1, ya), (b0, b1, yb) in zip(tops, tops[1:]):
        edge, land = a1 - 4, b0 + 9
        while x < edge:
            path.append((x, ya, run % 8)); x += step; run += 1
        x0, count = x, max(4, round((land - x) / step) + 2)
        lift = 24 + max(0, ya - yb) * .55
        for i in range(1, count + 1):
            u = i / count
            path.append((x0 + (land - x0) * u, ya + (yb - ya) * u - 4 * lift * u * (1 - u), 8 if u < .3 else 9 if u < .72 else 10))
        x = land
        path[-1] = (x, yb, 11); x += step
    count = len(path)
    move = ''.join(f'{i*100/count:.2f}%{{transform:translate({f(px)}px,{f(py)}px)}}' for i, (px, py, _) in enumerate(path))
    pose = ''.join(f'{i*100/count:.2f}%{{transform:translateX({-210*q}px)}}' for i, (_, _, q) in enumerate(path))
    still = min((p for p in path if p[2] == 9), key=lambda p: abs(p[0] - 300))
    k = tall / 160
    css = (f'.go{{transform:translate({f(still[0])}px,{f(still[1])}px)}}.pose{{transform:translateX(-1890px)}}'
           f'@media(prefers-reduced-motion:no-preference){{.go{{animation:go {count/fps:.2f}s linear infinite}}.pose{{animation:pose {count/fps:.2f}s step-end infinite}}}}'
           f'@keyframes go{{{move}100%{{transform:translate({f(path[-1][0])}px,{f(path[-1][1])}px)}}}}@keyframes pose{{{pose}}}')
    # What he leaves behind: the one flat red among the windows.
    trail = f'<path fill="{INK}" d="M-20 -118l-150 14 70 6 -130 22 96 0 -80 24 150 -16z"/><path fill="{RED}" d="M-20 -110l-132 10 62 6 -112 17 86 1 -66 17 138 -14z"/>'
    return css, (f'<g class="go"><g transform="scale({k:.4f})">{trail}<svg x="-92" y="-188" width="210" height="210" viewBox="0 0 210 210">'
                 f'<image class="pose" width="2520" height="210" href="{data("run.webp")}"/></svg></g></g>')


def scene(calendar):
    """Everything inside the rip, for the picture and for the monitor at the end."""
    c = city(calendar)
    hot, L = c['hot'], c['layers']
    left = not hot or hot['x'] > VX - 30
    label = f"{c['total']:,}"
    # The largest sign that still stands free above the roofs under it and below the torn page.
    for size in range(176, 60, -4):
        wide = width(label, size, 4)
        inset = 66 if wide > 220 else 112
        x0 = inset if left else W - 6 - inset - wide
        base = min([340] + [b.top - 30 for b in c['rows'][0] if b.x < x0 + wide + 14 and b.x + b.w > x0])
        if base - size * .86 > 205 and wide < 330:
            break
    span = (560, 850) if left else (-6, max(290, hot['x'] - 8))
    top = [f'<rect y="-90" width="{W}" height="990" fill="{RED}"/>', dawn(hot), far(), bridge(*span, 338, 196),
           sign(label, x0, base, size, 'start')]
    css, man = runner(c['rows'])
    return dict(css=css + '.w,.u{fill:none}@media(prefers-reduced-motion:no-preference){.tw0{animation:tw 5.3s step-end infinite}.tw1{animation:tw 3.9s -1.7s step-end infinite}.tw2{animation:tw 7.1s -3s step-end infinite}}@keyframes tw{0%,100%{opacity:1}22%{opacity:.12}30%{opacity:1}34%{opacity:.12}37%{opacity:1}72%{opacity:.12}81%{opacity:1}}',
                hot=hot, sky=''.join(top), rows=L, man=man, tram=tram(c['unit']), city=c)
