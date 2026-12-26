"""What he falls through under the city. One long picture; every piece knows the height it lives at, so it can be cut."""
from base64 import b64encode
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
import json, random

from city import BONE, INK, RED, W, f, poly
from lettering import width, word
from page import FONT, jag, line

KIT = Path(__file__).parent / 'kit'
SIZE = json.loads((KIT / 'kit.json').read_text())

# The way down. A cut between two pictures may only cross things that stand still, and every picture is a
# multiple of 20 high: only then does it land on whole pixels at 110, 125 and 150 % zoom, and no hairline shows.
CITY, SITE, BOOK, WRONG, MERGE, SABAH, BOSS, HARE, BIRDS, DESK, END = -80, 800, 1260, 1720, 1900, 2100, 2300, 2500, 2860, 3120, 3580
MID = 423                                   # the line that runs through all four videos

LEFT = [(482, -80), (446, -63), (456, -51), (386, -25), (400, -8), (304, 40), (322, 61), (190, 111), (208, 134), (70, 176), (84, 199), (18, 262), (24, 330), (8, 430), (18, 520), (6, 640), (20, 730), (10, 830),
        (30, 900), (12, 985), (24, 1090), (6, 1190), (20, 1300), (8, 1420), (26, 1530), (10, 1630), (128, 1692), (96, 1716), (14, 1768), (24, 1860), (8, 1940), (22, 2050), (8, 2160), (22, 2270), (8, 2380),
        (24, 2480), (10, 2590), (22, 2700), (12, 2806), (118, 2866), (84, 2888), (12, 2946), (22, 3040), (8, 3150), (22, 3260), (8, 3380), (20, 3431), (92, 3467), (78, 3481), (226, 3509), (208, 3521), (352, 3547), (340, 3554), (424, 3579)]
RIGHT = [(482, -80), (522, -66), (510, -50), (578, -28), (562, -10), (652, 35), (632, 56), (738, 105), (716, 129), (812, 184), (800, 223), (834, 300), (826, 430), (840, 520), (828, 650), (842, 740), (830, 830),
         (838, 930), (822, 1040), (836, 1150), (828, 1212), (650, 1268), (688, 1292), (832, 1346), (820, 1450), (838, 1560), (824, 1680), (840, 1790), (826, 1900), (838, 2010), (824, 2120), (840, 2230), (826, 2340),
         (836, 2430), (706, 2486), (736, 2510), (834, 2566), (824, 2680), (838, 2790), (826, 2900), (836, 3010), (776, 3082), (796, 3104), (838, 3160), (826, 3270), (838, 3380), (824, 3437), (742, 3473), (756, 3486), (614, 3513), (628, 3524), (500, 3551), (508, 3558), (424, 3579)]


@lru_cache(None)
def data(name):
    return 'data:image/webp;base64,' + b64encode((KIT / f'{name}.webp').read_bytes()).decode()


def img(name, x=0, y=0, k=1, extra='', at=True):
    """A packed picture. With `at` it keeps the place it had in its own set."""
    a, b, w, h = SIZE[name]
    a, b = (a, b) if at else (0, 0)
    return f'<image x="{f(x + a*k)}" y="{f(y + b*k)}" width="{f(w*k)}" height="{f(h*k)}" preserveAspectRatio="none" href="{data(name)}" {extra}/>'


class Scroll:
    """Collects pieces: inside the rip, or in front of the torn paper."""

    def __init__(self):
        self.items = []

    def put(self, y0, y1, svg, css='', over=False):
        self.items.append((y0, y1, svg, css, over))

    def cut(self, y0, y1, over):
        return [(s, c) for a, b, s, c, o in self.items if o == over and a < y1 and b > y0]


def move(css):
    return f'@media(prefers-reduced-motion:no-preference){{{css}}}'


def tear(y, seed, ink=9, lip=4, x0=-10, x1=W + 10, tilt=0, floor=1e9):
    """A jagged floor between two worlds: returns the outline points and its drawn edge."""
    pts = jag([(x0, y - tilt / 2), (x0 + (x1 - x0) * .27, y + 9 - tilt / 4), (x0 + (x1 - x0) * .33, y - 10), (x0 + (x1 - x0) * .62, y + 8), (x0 + (x1 - x0) * .7, y - 7 + tilt / 4), (x1, y + tilt / 2)], seed, .2, 11)
    pts = [(x, min(floor, max(v, y - 18))) for x, v in pts]     # never above the cut
    rng = random.Random(seed)
    low = [(x + rng.uniform(-3, 3), v + rng.uniform(lip, lip + ink)) for x, v in pts]
    thin = [(x, v + rng.uniform(.8, lip)) for x, v in pts]
    return pts, f'<path fill="{INK}" d="{line(pts + low[::-1])}Z"/><path fill="{BONE}" d="{line(pts + thin[::-1])}Z"/>'


def rays(cx, cy, n, colour, r=700, w=.5, turn=0.):
    return ''.join(poly([(cx, cy)] + [(cx + r * cos(a), cy + r * sin(a)) for a in (turn + (i - w / 2) * 2 * pi / n, turn + (i + w / 2) * 2 * pi / n)], colour) for i in range(n))


def star(cx, cy, r, fill):
    return poly([(cx + r * (1 if i % 2 == 0 else .45) * sin(i * pi / 5), cy - r * (1 if i % 2 == 0 else .45) * cos(i * pi / 5)) for i in range(10)], fill)


def title(text, x, y, size, fill, anchor='start', deep=5, edge=INK, track=1.5, weight=9):
    """Poster lettering: an ink body behind a flat face."""
    out = [word(text, x + i, y + i, size, edge, anchor, track, f'stroke="{edge}" stroke-width="{f(weight * 1000 / size)}" stroke-linejoin="round"') for i in (deep, deep * .5)]
    return ''.join(out) + word(text, x, y, size, fill, anchor, track, f'stroke="{edge}" stroke-width="{f(weight * 1000 / size)}" stroke-linejoin="round" paint-order="stroke"')


def shard(t, cx, cy, w, h, turn, inside, seed, name='', late=0):
    """A bit of the page, border and all, on its way down."""
    pts = jag([(-w/2 - 2, -h/2 + 6), (-w*.12, -h/2 - 1), (w/2 + 3, -h/2 - 9), (w/2 - 3, h*.18), (w/2 + 13, h/2 + 3), (w*.02, h/2 - 1), (-w*.2, h/2 + 9), (-w/2 - 11, h/2 - 3), (-w/2 + 2, h*.1)], seed, .1, 13)
    rng = random.Random(seed)
    lip = [(x * 1.0 + rng.uniform(-1, 1) + (2.5 if x > 0 else -2.5), y + (3 if y > 0 else -1.5)) for x, y in pts]
    body = (f'<path fill="{INK}" transform="translate(7 9)" d="{line(lip)}Z"/><path fill="{t["lip"]}" stroke="{INK}" stroke-width="1" d="{line(lip)}Z"/>'
            f'<path fill="{t["page"]}" d="{line(pts)}Z"/>{inside}')
    css = f'.{name}{{animation:{name} {5 + seed % 4}s {-late}s ease-in-out infinite alternate}}'
    sway = f'@keyframes {name}{{from{{transform:translateY(-5px) rotate(-3deg)}}to{{transform:translateY(7px) rotate(4deg)}}}}'
    return f'<g transform="translate({cx} {cy}) rotate({turn})"><g class="{name}">{body}</g></g>', move(css) + sway


def text(s, x, y, size, fill, weight=400, anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


# ---------------------------------------------------------------- the worlds, top to bottom

def kart(view, k=1., driver=None):
    """Him at the wheel; the origin is the ground under the middle of the kart."""
    a, b, w, h = SIZE['k-' + view]
    seat = {'side': (100, 101), 'back': (118, 100)}[view]
    who = driver or {'side': 'him-drive-side-1', 'back': 'him-drive-back-0'}[view]
    x0, y0 = -w * k / 2, -h * k * (.97 if view == 'side' else .95)
    return img(who, x0 + seat[0] * k, y0 + seat[1] * k, k * 2.05) + img('k-' + view, x0, y0, k, at=False)


def gamachine(S):
    S.put(CITY, BOOK + 60, f'<rect y="790" width="{W}" height="620" fill="{RED}"/>' + clip('un', [(0, 790), (W, 790), (W, 1400), (0, 1400)], rays(640, 1030, 26, '#d1001a', 760, .5, .06)) + f'<rect y="1218" width="{W}" height="300" fill="#232326"/>')
    y = 766
    S.put(SITE, BOOK, img('site', 0, y))
    # The wall plays what the app does: blocks, then a game out of them.
    x0, y0, w, h = SIZE['wall1']
    walls, css, n = [], '', 5
    for i in range(1, 5):
        walls.append(img(f'wall{i}', 0, y, extra=f'class="wa{i}" opacity="0"'))
        css += f'.wa{i}{{animation:wa{i} 7s step-end infinite}}@keyframes wa{i}{{0%{{opacity:0}}{26 + i*11 if i < 4 else 66}%{{opacity:1}}{37 + i*11 if i < 4 else 100}%{{opacity:0}}}}'
    S.put(y + y0, y + y0 + h, ''.join(walls), move(css.split('@keyframes')[0] if False else css))
    # The crane has the next block on its hook.
    c = 34
    block = (f'<path stroke="{INK}" stroke-width="3" fill="none" d="M0 -260V-{c+34}M0 -{c+34}L-{c} -{c*.62:.0f}M0 -{c+34}L{c} -{c*.62:.0f}"/><path fill="{INK}" d="M-7 -{c+44}h14v14l-7 6 -7 -6z"/>'
             + poly([(-c*1.3, -c*.5), (0, -c*1.0), (c*1.3, -c*.5), (0, 0)], BONE, f'stroke="{INK}" stroke-width="2.5" stroke-linejoin="round" ') + poly([(-c*1.3, -c*.5), (0, 0), (0, c*1.35), (-c*1.3, c*.85)], '#9d9b96', f'stroke="{INK}" stroke-width="2.5" stroke-linejoin="round" ')
             + poly([(c*1.3, -c*.5), (0, 0), (0, c*1.35), (c*1.3, c*.85)], '#4b4b50', f'stroke="{INK}" stroke-width="2.5" stroke-linejoin="round" ')
             + f'<path stroke="#6d6c69" stroke-width="1.2" fill="none" d="M{-c*.65} {-c*.25}V{c*1.1:.1f}M{-c*1.3} {c*.17:.1f}L0 {c*.67:.1f} {c*1.3} {c*.17:.1f}M{c*.65} {-c*.25}V{c*1.1:.1f}M{-c*.65} {-c*.75}L{c*.65} {-c*.25}M{c*.65} {-c*.75}L{-c*.65} {-c*.25}"/>')
    S.put(SITE, BOOK, f'<g transform="translate(748 1010) scale(1.250)"><g class="load">{block}</g></g>', move('.load{animation:load 5s ease-in-out infinite alternate}') + '.load{transform-origin:0 -260px}@keyframes load{from{transform:rotate(-3deg) translateY(-10px)}to{transform:rotate(3deg) translateY(26px)}}')
    # Down from the last roof, over the blocks, and on the key with both feet.
    path = [(0, 806, 826, 'leap-fall'), (13, 512, 1176, 'stomp-hit'), (18, 492, 1176, 'leap-tuck'), (22, 448, 1128, 'leap-tuck'), (27, 402, 1208, 'stomp-hit'), (31, 392, 1208, 'leap-tuck'), (35, 350, 1158, 'leap-tuck'), (40, 304, 1240, 'stomp-hit'),
            (46, 296, 1240, 'stomp-up'), (54, 226, 1106, 'stomp-up'), (60, 176, 1256, 'stomp-hit'), (64, 172, 1256, 'stomp-proud'), (92, 172, 1256, 'leap-fall'), (96, 90, 1120, 'leap-fall'), (100, -70, 1090, 'leap-fall')]
    walk = ''.join(f'{p}%{{transform:translate({x}px,{v}px)}}' for p, x, v, _ in path)
    names = ('leap-fall', 'stomp-hit', 'leap-tuck', 'stomp-up', 'stomp-proud')
    figs, css = [], f'.fall{{transform:translate(172px,1256px)}}' + move('.fall{animation:fall 6.4s linear infinite}') + f'@keyframes fall{{{walk}}}'
    for n in names:
        key, on = [], None
        for p, _, _, q in path:
            if (q == n) != on:
                on = q == n; key.append(f'{p}%{{opacity:{int(on)}}}')
        c = 'fa-' + n.split('-')[1]
        css += f'.{c}{{opacity:{int(n == "stomp-proud")}}}' + move(f'.{c}{{animation:{c} 6.4s step-end infinite}}') + f'@keyframes {c}{{{"".join(key)}}}'
        figs.append(img('him-' + n, extra=f'class="{c}"'))
    burst = ''.join(poly([(0, 0), (r * cos(a - .09), r * sin(a - .09) * .5), ((r + 34) * cos(a), (r + 34) * sin(a) * .5), (r * cos(a + .09), r * sin(a + .09) * .5)], c)
                    for i, (r, c) in enumerate([(64, BONE), (46, RED), (76, INK), (52, BONE), (70, RED), (44, BONE), (74, INK), (58, RED), (66, BONE)]) for a in [pi + (i + .5) * pi / 9])
    css += '.hit{transform:translate(170px,1262px) scale(0)}' + move('.hit{animation:hit 6.4s linear infinite}') + '@keyframes hit{0%,59.5%{transform:translate(170px,1262px) scale(.2);opacity:0}60%{opacity:1}63%{transform:translate(170px,1262px) scale(1);opacity:1}68%{transform:translate(170px,1262px) scale(1.1);opacity:0}100%{transform:translate(170px,1262px) scale(.2);opacity:0}}'
    S.put(SITE, BOOK, f'<g class="hit">{burst}</g><g class="fall"><g transform="scale(-1 1)">{"".join(figs)}</g></g>', css)


def popup(S):
    y = 1246
    floor = ''.join(f'M{x} 1322L{(x-423)*2.6+423:.0f} 1760' for x in range(-420, 1300, 86)) + ''.join(f'M0 {1322+i*i*9+i*14}H846' for i in range(7))
    S.put(BOOK, WRONG + 40, f'<rect y="1336" width="{W}" height="420" fill="#232326"/><path stroke="#3d3d42" stroke-width="1" d="{floor}"/>')
    S.put(BOOK, WRONG - 20, img('site-tail', 0, 766) + img('book', 0, y)); S.put(WRONG - 20, WRONG + 40, img('book-tail', 0, y))
    x0, y0, w, h = SIZE['race']
    step = 3.6 / 32
    rows = ''.join(f'{i*25}%{{transform:translateY({-h*i:.1f}px)}}' for i in range(4))
    S.put(y + y0, WRONG - 20, f'<svg x="{f(x0)}" y="{f(y+y0)}" width="{f(w)}" height="{f(h)}" viewBox="0 0 {f(w)} {f(h)}"><g class="ry"><image class="rx" width="{f(w*8)}" height="{f(h*4)}" preserveAspectRatio="none" href="{data("race")}"/></g></svg>',
          move(f'.rx{{animation:rx {step*8:.3f}s steps(8) infinite}}.ry{{animation:ry {step*32:.3f}s step-end infinite}}') + f'@keyframes rx{{to{{transform:translateX({-w*8:.1f}px)}}}}@keyframes ry{{{rows}}}')
    # He leaves the book at full speed.
    flyer = f'<g transform="rotate(15)">{kart("side", .78)}</g>'
    lines = ''.join(f'<path fill="{c}" d="M{-150-a} {b}l{120+a*.4:.0f} -3 -{118+a*.4:.0f} 7z"/>' for a, b, c in ((40, -34, BONE), (96, -8, RED), (10, 14, BONE)))
    S.put(1540, WRONG - 20, f'<g transform="translate(716 1652)"><g transform="rotate(15)">{lines}</g><g class="kf">{flyer}</g></g>',
          move('.kf{animation:kf .5s ease-in-out infinite alternate}') + '@keyframes kf{from{transform:translate(-3px,-3px) rotate(-1deg)}to{transform:translate(4px,3px) rotate(1.4deg)}}', over=True)


def halves(y0, y1, a, b, seed):
    """Two worlds that meet on the line down the middle."""
    edge = jag([(MID, y0), (MID - 9, (y0 * 2 + y1) / 3), (MID + 8, (y0 + y1 * 2) / 3), (MID, y1)], seed, .22, 12)
    return (f'<path fill="{a}" d="M-10 {y0}H{MID}' + 'L' + ' '.join(f'{f(x)} {f(y)}' for x, y in edge) + f'H-10z"/>',
            f'<path fill="{b}" d="M856 {y0}H{MID}' + 'L' + ' '.join(f'{f(x)} {f(y)}' for x, y in edge) + 'H856z"/>', edge)


def clip(name, pts, inner):
    return f'<clipPath id="{name}"><path d="{line(pts)}Z"/></clipPath><g clip-path="url(#{name})">{inner}</g>'


def videos(S):
    cuts = {y: tear(y, i + 60) for i, y in enumerate((WRONG, MERGE, SABAH, BOSS, HARE))}

    def world(name, y0, y1, paint, lights=''):
        """Its own slice whole, and only a strip of it under the next torn edge."""
        frame = lambda tag, inner: clip(name + tag, cuts[y0][0] + cuts[y1][0][::-1], inner)
        S.put(y0 - 20, y1 - 20, frame('', paint(img) + lights) + cuts[y0][1])
        S.put(y1 - 20, y1 + 30, frame('t', paint(lambda n, *a, **k: img(n + '-tail', *a, **k))))

    # 1. She agrees with everything. Then she does not.
    a, b, edge = halves(1680, 1940, '#cbb6f6', RED, 3)
    path = 'L' + ' '.join(f'{f(x)} {f(y)}' for x, y in edge)
    grid = '<path stroke="#e9defd" stroke-width="1.6" d="' + ''.join(f'M{x} 1680V1940' for x in range(4, MID, 34)) + ''.join(f'M0 {y}H{MID}' for y in range(1700, 1940, 34)) + '"/>'
    pink = '<path fill="#f8c3e4" d="M0 1852l90 -26 70 14 120 -30 150 18v120H0z"/><path fill="#a9ead2" d="M0 1886l110 -22 130 16 190 -26v90H0z"/>'
    seam = f'<path fill="none" stroke="{INK}" stroke-width="7" stroke-linejoin="bevel" d="{line(edge)}"/><path fill="none" stroke="{BONE}" stroke-width="2.6" stroke-linejoin="bevel" d="{line(edge)}"/>'
    sz = 67
    stars = ''.join(star(275 - i * 26.5, 1838, 19, INK) + star(274 - i * 26.5, 1836, 14, BONE) for i in range(6))
    words = (title("YOU'RE", 290, 1804, sz, '#ff5fae', 'end', 4, '#fff7ff', weight=8) + title('F', 128, 1868, sz, BONE, 'end') + stars
             + title('ABSOLUTELY', 556, 1801, 57, BONE) + title('WRONG!!!', 556, 1868, sz, BONE))

    def wrong(img):
        girl = (clip('gl', [(0, 1600), (MID, 1600)] + edge + [(MID, 1960), (0, 1960)], img('sweet', 243, 1692, 1.125))
                + clip('gr', [(846, 1600), (MID, 1600)] + edge + [(MID, 1960), (846, 1960)], img('wrong', 243, 1692, 1.125)))
        dark = f'<clipPath id="dk"><path d="M856 1680H{MID}{path}H856z"/></clipPath><g clip-path="url(#dk)">{rays(MID, 1800, 22, INK, 620, .42, .1)}</g>'
        return a + grid + pink + b + dark + girl + seam
    world('w1', WRONG, MERGE, wrong, words)
    # And once in a while all of her stops pretending. It tears off above the cut: the next picture keeps the calm.
    shell, lip = tear(1853, 90, floor=1865)
    cut = max(i for i, p in enumerate(shell) if p[0] < MID)
    left = [p for p in cuts[WRONG][0] if p[0] < MID] + [(MID, 1724), (MID + 3, 1864)] + shell[:cut + 1][::-1]
    slip = (clip('ps', left, f'<path fill="{INK}" d="M-10 1690H{MID}V1880H-10z"/>' + rays(MID, 1800, 22, RED, 620, .42, .24)) + clip('pw', cuts[WRONG][0] + shell[::-1], img('wrong', 243, 1692, 1.125)) + clip('pt', [(-10, 1840), (MID, 1840), (MID, 1880), (-10, 1880)], lip)
            + cuts[WRONG][1] + title("YOU'RE", 290, 1804, sz, BONE, 'end') + title('F', 128, 1868, sz, BONE, 'end') + stars)
    S.put(WRONG, MERGE - 20, f'<g class="slip">{slip}</g>', '.slip{opacity:0}' + move('.slip{animation:slip 5.2s step-end infinite}') + '@keyframes slip{0%{opacity:0}74%{opacity:1}76%{opacity:0}78%{opacity:1}92%{opacity:0}}')
    S.put(WRONG, MERGE - 20, f'<g transform="translate({MID} 1875)"><g class="dr">{kart("back", .37)}</g></g>', move('.dr{animation:dr .34s ease-in-out infinite alternate}') + '@keyframes dr{from{transform:translateY(-1.2px) rotate(-.6deg)}to{transform:translateY(1.2px) rotate(.8deg)}}')

    # Now and then the other face shows through.
    peek = clip('pk', [(300, 1762), (MID + 4, 1748), (MID + 4, 1776), (296, 1788)], img('wrong', 243, 1692, 1.125)) + clip('pl', [(MID - 2, 1790), (546, 1782), (550, 1806), (MID - 2, 1818)], img('sweet', 243, 1692, 1.125))
    S.put(WRONG, MERGE - 20, f'<g class="peek">{peek}</g>', '.peek{opacity:0}' + move('.peek{animation:peek 3.4s step-end infinite}') + '@keyframes peek{0%{opacity:0}61%{opacity:1}64%{opacity:0}67%{opacity:1;transform:translateX(5px)}73%{opacity:0}}')

    # 2. Two girls and one line of code.
    c, d, edge2 = halves(1885, 2135, '#1238ff', '#ff5200', 4)
    beams = ''.join(f'<path stroke="{k}" stroke-width="3" d="M{x} 1880L{x2} 2140"/>' for x, x2, k in ((40, 250, '#5fc4ff'), (330, 60, '#5fc4ff'), (210, 400, '#2f63ff'), (520, 800, '#ffb21a'), (800, 560, '#ffb21a'), (640, 470, '#ff8a00')))
    seam2 = f'<path fill="none" stroke="{INK}" stroke-width="8" stroke-linejoin="bevel" d="{line(edge2)}"/><path fill="none" stroke="{BONE}" stroke-width="3" stroke-linejoin="bevel" d="{line(edge2)}"/>'
    board = poly([(296, 1931), (556, 1926), (562, 2060), (290, 2065)], INK) + poly([(301, 1936), (551, 1931), (556, 2055), (296, 2060)], 'none', f'stroke="{BONE}" stroke-width="2" ')
    split = ''.join(f'<clipPath id="{n}"><path d="M{p}z"/></clipPath>' for n, p in (('ml', f'200 1900H{MID}V2090H200'), ('mr', f'{MID} 1900H640V2090H{MID}')))
    def both(txt, y, size):
        return ''.join(f'<g clip-path="url(#{q})"><g class="{q[1]}f">{word(txt, 426, y, size, col, "middle", 1.5)}</g></g>' for q, col in (('ml', '#8fd4ff'), ('mr', '#ffc78a')))
    world('w2', MERGE, SABAH, lambda img: c + d + beams + seam2 + f'<g class="b1">{img("blue2", -8, 1890, 1.0)}</g><g class="b2">{img("orange2", 520, 1886, .93)}</g>', board + split + both('MERGE', 1991, 66) + both('CONFLICT', 2050, 62))

    # They lean into the beat, 63 to the minute. A skew about the cut leaves the cut itself in place.
    S.put(MERGE - 20, SABAH - 20, '', move('.b1{animation:b1 .952s cubic-bezier(.3,0,.2,1) infinite alternate}.b2{animation:b2 .952s cubic-bezier(.3,0,.2,1) infinite alternate}.lf{animation:lf .952s step-end infinite}.rf{animation:lf .952s -.476s step-end infinite}')
          + '.b1{transform-origin:170px 2080px}.b2{transform-origin:690px 2080px}@keyframes b1{from{transform:none}to{transform:skewX(-3.4deg)}}@keyframes b2{from{transform:none}to{transform:skewX(3.4deg)}}@keyframes lf{0%{opacity:1}50%{opacity:.62}}')

    # 3. The two of them touch across the night, every morning.
    world('w3', SABAH, BOSS, lambda img: '<rect y="2070" width="423" height="270" fill="#152347"/><rect x="423" y="2070" width="430" height="270" fill="#f1ebdd"/>' + img('sabah', 0, 2060),
          f'<path fill="#152347" d="M204 2216l220 -3v60H198z"/><path fill="#f1ebdd" stroke="#152347" stroke-width="3" d="M423 2214l152 3 7 56H423z"/>'
          + word('HER SABAH', 413, 2261, 46, '#f6cf4a', 'end', 1) + word('BAŞTAN', 434, 2261, 46, '#152347', 'start', 1))
    S.put(SABAH, BOSS - 20, f'<path stroke="#152347" stroke-width="3" d="M600 2268H846"/><g transform="translate(702 2268)"><g class="by"><g class="dr">{kart("side", .5, "him-drive-side-2")}<path fill="#f6cf4a" stroke="{INK}" stroke-width="1.500" transform="rotate(-7)" d="M-26 -46h24v24h-24z"/><path stroke="{INK}" stroke-width="1.600" transform="rotate(-7)" d="M-21 -39h14M-21 -33h11"/></g></g></g>',
          move('.by{animation:by 3.6s cubic-bezier(.6,0,.3,1) infinite alternate}') + '@keyframes by{0%,14%{transform:translateX(-38px)}100%{transform:translateX(70px)}}')
    # The notes let go of the night and land in the morning.
    rng, notes, css = random.Random(9), '', ''
    for i, (x, y, dx, dy) in enumerate(((236, 2150, 420, 22), (176, 2190, 500, -34), (250, 2205, 560, -64), (120, 2142, 620, 30), (212, 2124, 340, 14), (66, 2196, 640, -22))):
        turn, d = rng.choice((-1, 1)) * rng.randint(150, 330), rng.uniform(5.2, 7.4)
        notes += f'<g transform="translate({x} {y})"><g class="n{i}"><path fill="#f6cf4a" stroke="#152347" stroke-width="1.200" d="M-12 -12H12V12H-12z"/><path stroke="#152347" stroke-width="1.500" d="M-7 -5H7M-7 0H5M-7 5H6"/></g></g>'
        css += (f'.n{i}{{transform:translate({dx*.62:.0f}px,{dy-14}px) rotate({turn*.62:.0f}deg)}}' + move(f'.n{i}{{animation:n{i} {d:.1f}s -{rng.uniform(0, 6):.1f}s cubic-bezier(.45,.1,.6,.95) infinite}}')
                + f'@keyframes n{i}{{0%{{transform:none;opacity:0}}6%{{opacity:1}}50%{{transform:translate({dx*.5:.0f}px,{dy-26}px) rotate({turn*.5:.0f}deg)}}90%{{opacity:1}}100%{{transform:translate({dx}px,{dy}px) rotate({turn}deg);opacity:0}}}}')
    S.put(SABAH, BOSS - 20, notes, css)

    # Where the hands meet.
    touch = ''.join(poly([(-2.2, -r0), (2.2, -r0), (.6, -r1), (-.6, -r1)], '#f6cf4a', f'transform="translate(425 2178) rotate({a})" ') for a, r0, r1 in ((0, 30, 50), (40, 30, 46), (80, 32, 50), (-40, 30, 46), (-80, 32, 50)))
    S.put(SABAH, BOSS - 20, f'<g class="tc">{touch}</g>', move('.tc{animation:tc 2.8s ease-out infinite}') + '.tc{transform-origin:425px 2178px}@keyframes tc{0%,20%{transform:scale(.7);opacity:0}30%{opacity:1}60%{transform:scale(1.15);opacity:1}80%,100%{transform:scale(1.3);opacity:0}}')

    # 4. The boss they patched. He gets out to look up at him.
    world('w4', BOSS, HARE, lambda img: '<rect y="2270" width="846" height="260" fill="#f7e6b8"/>' + rays(MID, 2380, 24, '#eeb033', 640, .5, .13) + f'<g class="boss">{img("boss", 108, 2262, .84)}</g>',
          f'<path fill="#fdf0cb" stroke="{INK}" stroke-width="4" d="M44 2412l226 -4 10 58 -244 4z"/><path fill="#fdf0cb" stroke="{INK}" stroke-width="4" d="M584 2408l178 3 8 57 -196 -3z"/>' + word('VORATHUL:', 158, 2458, 50, INK, 'middle', 1) + word('NERFED', 672, 2457, 50, '#6a22d8', 'middle', 1))
    eyes = ''.join(poly([(x + r * (1 if i % 2 == 0 else .3) * sin(i * pi / 4), 2411 - r * (1 if i % 2 == 0 else .3) * cos(i * pi / 4)) for i in range(8)], '#c79bff') for x, r in ((395, 13), (451, 13)))
    S.put(BOSS, HARE - 20, f'<g class="ey">{eyes}</g>', move('.boss{animation:boss 1.9s ease-in-out infinite alternate}.ey{animation:ey 3.1s ease-in-out infinite}') + '.ey{opacity:.6}.boss{transform-origin:423px 2480px}@keyframes boss{to{transform:scaleY(1.045)}}@keyframes ey{0%,100%{opacity:0}45%,60%{opacity:1}}')
    S.put(BOSS + 20, HARE - 20, f'<g transform="translate(84 2406)">{img("him-face-up", k=.92)}</g>')


def source(S, t):
    pts, edge = tear(HARE, 64)
    S.put(HARE - 20, BIRDS + 30, f'<path fill="{RED}" d="{line(pts)}V{BIRDS+60}H-10z"/>' + clip('w5', pts + [(860, BIRDS + 60), (-10, BIRDS + 60)], rays(560, 2650, 26, '#d1001a', 700, .5)) + edge)
    S.put(HARE, BIRDS, f'<g class="wheel">{img("wheel", 588 - 495*.74, 2648 - 193*.74, .74)}</g>', '.wheel{transform-origin:588px 2648px}' + move('.wheel{animation:wheel 12s linear infinite}') + '@keyframes wheel{to{transform:rotate(360deg)}}')
    y = 2712 - 385
    # The strip has a hole. That frame is him.
    cell = f'<path fill="{RED}" stroke="{INK}" stroke-width="4" d="M338 {y+393}h100v82h-100z"/><path fill="{BONE}" d="{"".join(f"M{342+i*10} {y+396}h5v6h-5zM{342+i*10} {y+466}h5v6h-5z" for i in range(10))}"/>'
    S.put(y + 380, y + 545, f'<rect y="{y+470}" width="846" height="160" fill="#232326"/>' + img('strip', 0, y) + cell)
    S.put(HARE, BIRDS - 20, title('OPEN', 44, 2612, 98, BONE) + title('SOURCE', 44, 2704, 98, BONE))
    S.put(HARE + 10, 2790, f'<g class="hare">{img("hare", 366 - 238*.95, 2500 - 37*.95, .95)}</g>', '.hare{transform-origin:590px 2660px}' + move('.hare{animation:hare .62s ease-in-out infinite alternate}') + '@keyframes hare{from{transform:translate(-9px,3px) rotate(-1.8deg)}to{transform:translate(9px,-4px) rotate(2deg)}}', over=True)
    S.put(2690, 2812, f'<g transform="translate(392 2802)"><g class="out">{img("him-run-side-7", 0, 0, 1.02)}</g></g>', move('.out{animation:out .62s ease-in-out infinite alternate}') + '@keyframes out{from{transform:translate(-3px,1px)}to{transform:translate(5px,-3px)}}', over=True)
    # Six of these arrived.
    icon = 'M1.5 3.25a2.25 2.25 0 1 1 3 2.122v5.256a2.251 2.251 0 1 1-1.5 0V5.372A2.25 2.25 0 0 1 1.5 3.25Zm5.677-.177L9.573.677A.25.25 0 0 1 10 .854V2.5h1A2.5 2.5 0 0 1 13.5 5v5.628a2.251 2.251 0 1 1-1.5 0V5a1 1 0 0 0-1-1h-1v1.646a.25.25 0 0 1-.427.177L7.177 3.427a.25.25 0 0 1 0-.354Z'
    for i, (x, v, r) in enumerate(((96, 2799, -5), (228, 2801, 4), (360, 2798, -3), (492, 2801, 5), (624, 2798, -4), (756, 2800, 3))):
        S.put(BIRDS - 60, BIRDS - 20, f'<g transform="translate({x} {v}) rotate({r})"><g class="mg{i}"><rect x="-49" y="-13" width="102" height="33" rx="16.5" fill="{INK}"/><rect x="-52" y="-17" width="102" height="33" rx="16.5" fill="#8250df" stroke="{INK}" stroke-width="2"/><path transform="translate(-43 -9.500) scale(1.15)" fill="#fff" d="{icon}"/>{text("Merged", -21, 5.500, 17, "#fff", 600)}</g></g>',
              move(f'.mg{i}{{animation:mg {3 + i*.4:.1f}s {-i*.7:.1f}s ease-in-out infinite alternate}}') + '@keyframes mg{from{transform:translateY(-3px) rotate(-2deg)}to{transform:translateY(4px) rotate(3deg)}}', over=True)


def tools(S):
    pts, edge = tear(BIRDS, 71, tilt=8)
    S.put(BIRDS - 20, DESK - 20, clip('w6', pts + [(860, DESK + 60), (-10, DESK + 60)], f'<rect y="2820" width="846" height="360" fill="{RED}"/><circle cx="423" cy="3010" r="196" fill="{INK}"/><circle cx="423" cy="3010" r="188" fill="{BONE}"/><circle cx="423" cy="3010" r="152" fill="{RED}"/>'
          + ''.join(f'<path fill="{RED}" d="M{x} {2985+i*16}h90v5h-90z"/>' for i in range(3) for x in (210, 546))
          + img('terrace', 0, 2598) + ''.join(f'<g class="rv{i}">' + clip(f'rv{i}', [(x0, 2800), (x0 + 423, 2800), (x0 + 423, 3180), (x0, 3180)], img('ravens', 0, 2782)) + '</g>' for i, x0 in enumerate((0, 423))) + title('HARNESS', 424, 2966, 78, BONE, 'middle')) + edge, move('.rv0{animation:rv0 3.4s ease-in-out infinite}.rv1{animation:rv1 3.4s -.5s ease-in-out infinite}')
          + '.rv0{transform-origin:120px 3100px}.rv1{transform-origin:726px 3100px}@keyframes rv0{0%,35%,100%{transform:none}45%,60%{transform:skewX(-4deg) scaleY(.985)}70%{transform:skewX(1deg)}}@keyframes rv1{0%,35%,100%{transform:none}45%,60%{transform:skewX(4deg) scaleY(.985)}70%{transform:skewX(-1deg)}}')
    S.put(DESK - 20, DESK + 30, f'<rect y="3090" width="846" height="70" fill="{RED}"/>' + img('terrace-tail', 0, 2598) + img('ravens-tail', 0, 2782))
    S.put(2950, DESK - 20, f'<g transform="translate(266 3034)">{img("him-stomp-proud", k=.66)}</g>')
    for i, x in enumerate((336, 423, 510)):
        S.put(2976, 3078, f'<g transform="translate({x} 3030)"><g class="se{i}">{img(f"seal{i}", -150*.36, -150*.36, .36)}</g></g>',
              move(f'.se{i}{{animation:se 2.4s {-i*.8:.1f}s ease-in-out infinite}}') + '@keyframes se{0%,60%,100%{transform:none}75%{transform:scale(1.1)}}')


def desk(S, scene):
    # The monitor plays the same loop as the city above.
    y = 3096
    pts, edge = tear(DESK, 77, tilt=-6)
    q = [(83.5, 126.5), (482, 150.5), (485, 352), (83, 368)]
    # The same city once more. An affine picture of it; the bezel hides what perspective would add.
    sx, top, bot = 860, 100, 590
    a, b = (q[1][0] - q[0][0] + 12) / sx, (q[1][1] - q[0][1]) / sx
    d = (q[3][1] - q[0][1] + 12) / (bot - top)
    r = scene['rows']
    live = scene['sky'] + r['row0'] + r['row1'] + scene['man'] + r['row2']
    screen = (f'<clipPath id="sc"><path d="M{q[0][0]-4} {q[0][1]-4}L{q[1][0]+4} {q[1][1]-4} {q[2][0]+4} {q[2][1]+4} {q[3][0]-4} {q[3][1]+4}z"/></clipPath>'
              f'<g clip-path="url(#sc)"><g transform="matrix({a:.5f} {b:.5f} 0 {d:.5f} {q[0][0]-6} {q[0][1]-8-top*d:.2f})">{live}</g><path fill="#fff" opacity=".07" d="M300 100L420 100 250 400 120 400z"/></g>')
    S.put(DESK - 20, END, clip('w7', pts + [(860, END + 40), (-10, END + 40)], f'<g transform="translate(0 {y})">' + img('end-room') + screen + img('end-desk') + img('end-items') + f'<g class="nod">{img("end-body-away")}</g>' + img('end-chair') + '</g>') + edge, scene['css'] + '.nod{transform-origin:690px 560px}' + move('.nod{animation:nod .952s cubic-bezier(.3,0,.2,1) infinite alternate}') + '@keyframes nod{from{transform:rotate(-.5deg)}to{transform:rotate(.9deg)}}')


def bits(S, t):
    """What else comes off the page."""
    sq = lambda cs: ''.join(f'<rect x="{-25+i%4*13}" y="{-19+i//4*13}" width="10.500" height="10.500" rx="2" fill="{t["levels"][c]}"/>' for i, c in enumerate(cs))
    button = lambda label, w, fill, ink: f'<rect x="{-w/2}" y="-16" width="{w}" height="32" rx="6" fill="{fill}" stroke="{t["line"]}"/>{text(label, 0, 5.500, 15, ink, 600, "middle")}'
    for k, (x, y, w, h, r, inside, seed, over) in enumerate([
        (768, 1150, 104, 60, -17, button('Follow', 84, t['button'], t['text']), 22, True),
        (566, 1010, 74, 58, 29, sq([4, 4, 2, 0, 3, 1, 0, 0, 1, 0, 0, 1]), 25, False),
        (70, 1405, 132, 62, 12, f'<path fill="none" stroke="{t["line"]}" d="M-60 40V-12a8 8 0 0 1 8 -8H70"/>' + f'<text x="-48" y="8" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="15" fill="{t["text"]}">README.md</text>', 23, True),
        (800, 2080, 84, 56, -16, button('★ Star', 74, t['button'], t['text']), 24, True),
        (46, 1900, 82, 54, 15, button('⑂ Fork', 72, t['button'], t['text']), 27, True),
        (800, 2338, 92, 52, 13, button('Code ▾', 80, t['green'], '#fff'), 28, True),
        (70, 3086, 104, 54, -12, text('Overview', 0, 4, 15, t['text'], 600, 'middle') + '<path fill="#fd8c73" d="M-46 15h92v2.500h-92z"/>', 29, True),
    ]):
        svg, css = shard(t, x, y, w, h, r, inside, seed, f'pb{k}', k * 1.3)
        S.put(y - 60, y + 62, svg, css, over)


def foot(cal, t):
    """The last line of GitHub's own chart, where the page is whole again."""
    y = END - 14
    return (text('Learn how we count contributions', 3, y, 14, t['sub']) + text('Less', 690, y, 14, t['sub'])
            + ''.join(f'<rect x="{724+i*16}" y="{y-11}" width="12" height="12" rx="2" fill="{c}"/>' for i, c in enumerate(t['levels'])) + text('More', 807, y, 14, t['sub']))
