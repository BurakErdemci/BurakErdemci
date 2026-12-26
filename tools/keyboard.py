"""The rest of the keyboard. PRESS is one key; these lie under it, and every one of them is a link.

    python3 tools/keyboard.py        writes the block between <!-- keys --> and <!-- /keys --> in README.md

A key is one picture of a fixed size, so its name stays as large on a phone as on a desktop. The widths are parts
of a real key row: three units (274) fill a phone, nine (822) fill the page. Every group adds up to three units,
so both break at the same places, and the crack always runs down the middle.
"""
from math import cos, hypot, pi, sin
from pathlib import Path
import random

from city import BONE, INK, RED, W, f, poly
from key import BEAT
from lettering import width, word
from page import jag, line

# Three units must fit a 340 px phone (274 inside GitHub's margins) and one more key must not fit a large one (374): then
# every phone breaks the rows at the same places. A group must not begin with a key of one unit: it would slip up a row.
UNIT = {1: 91, 1.5: 137, 2: 183, 3: 274}
GREY, DIM, PURPLE = '#9d9b96', '#d9d5cb', '#8250df'
GH = 'https://github.com/'
SX = 19                                     # how far a cap leans back to the right: the view of the big key
CRACK = [(-3, 0), (4, .13), (-6, .27), (3, .4), (-2, .52), (7, .66), (-5, .8), (2, .92), (-3, 1)]
MERGED = 'M1.5 3.25a2.25 2.25 0 1 1 3 2.122v5.256a2.251 2.251 0 1 1-1.5 0V5.372A2.25 2.25 0 0 1 1.5 3.25Zm5.677-.177L9.573.677A.25.25 0 0 1 10 .854V2.5h1A2.5 2.5 0 0 1 13.5 5v5.628a2.251 2.251 0 1 1-1.5 0V5a1 1 0 0 0-1-1h-1v1.646a.25.25 0 0 1-.427.177L7.177 3.427a.25.25 0 0 1 0-.354Z'


# ---------------------------------------------------------------- signs, drawn in a unit square lying on the cap

def sign(kind, dark):
    ink = BONE if dark else INK
    P = lambda pts, c: poly([(x * 100, y * 100) for x, y in pts], c)
    if kind == 'return':
        return P([(.74, .04), (.94, .04), (.94, .7), (.38, .7), (.38, .96), (.04, .56), (.38, .16), (.38, .42), (.74, .42)], RED)
    if kind == 'relay':
        return ''.join(P([(x, .14), (x + .16, .14), (x + .38, .5), (x + .22, .5)], ink) + P([(x + .22, .5), (x + .38, .5), (x + .16, .86), (x, .86)], RED) for x in (.02, .3, .58))
    if kind == 'layers':
        return ''.join(P([(.08, y), (.5, y - .2), (.92, y), (.5, y + .24)], RED) + P([(.08, y - .1), (.5, y - .32), (.92, y - .1), (.5, y + .12)], ink) for y in (.74, .5)) + P([(.08, .22), (.5, .0), (.92, .22), (.5, .44)], RED)
    if kind == 'cursor':
        return P([(.2, -.04), (.88, .56), (.57, .6), (.74, .94), (.54, 1.02), (.39, .69), (.2, .88)], ink) + P([(.29, .74), (.39, .69), (.54, 1.02), (.45, 1.04)], RED)
    if kind == 'robot':
        o, n = '#ff7a3c', '#17171a'
        return (P([(.12, .3), (.18, -.04), (.38, .16), (.62, .16), (.82, -.04), (.88, .3), (.96, .5), (.88, .88), (.7, 1), (.3, 1), (.12, .88), (.04, .5)], n) + P([(.18, .32), (.82, .32), (.88, .56), (.82, .86), (.18, .86), (.12, .56)], o)
                + P([(.25, .41), (.75, .41), (.8, .57), (.75, .77), (.25, .77), (.2, .57)], n) + P([(.34, .47), (.44, .47), (.44, .69), (.34, .69)], BONE) + P([(.56, .47), (.66, .47), (.66, .69), (.56, .69)], BONE))
    if kind == 'code':
        return P([(.3, .1), (.42, .24), (.2, .5), (.42, .76), (.3, .9), (-.04, .5)], ink) + P([(.7, .1), (1.04, .5), (.7, .9), (.58, .76), (.8, .5), (.58, .24)], ink) + P([(.53, .02), (.64, .02), (.47, .98), (.36, .98)], RED)
    if kind == 'flag':
        return P([(0, 0), (1, 0), (1, 1), (0, 1)], BONE) + ''.join(P([(i / 6, j / 3), ((i + 1) / 6, j / 3), ((i + 1) / 6, (j + 1) / 3), (i / 6, (j + 1) / 3)], INK) for i in range(6) for j in range(3) if (i + j) % 2)
    if kind == 'play':
        return P([(.16, .02), (.92, .5), (.16, .98)], RED)
    if kind == 'loop':
        turn = [(-.12 + i * .1) * pi for i in range(17)]
        ring = lambda q: [(.5 + q * cos(a), .5 + q * sin(a)) for a in turn]
        return P(ring(.52) + ring(.31)[::-1], ink) + P([(.5, -.16), (.9, .1), (.5, .38)], RED)
    if kind == 'merged':
        return f'<path transform="scale(6.25)" fill="{PURPLE}" d="{MERGED}"/>'
    if kind == 'eye':                       # one eye, half sweet, half raging
        return (P([(0, .6), (.2, .2), (.5, .08), (.5, .96), (.2, .9)], '#fff7ff') + P([(.24, .3), (.5, .18), (.5, .92), (.28, .84), (.18, .56)], '#8a5cf0') + P([(.33, .34), (.43, .44), (.36, .58), (.27, .46)], '#fff')
                + P([(.5, .08), (.84, -.08), (1.04, .5), (.82, .9), (.5, .96)], INK) + P([(.5, .26), (.68, .34), (.76, .54), (.66, .76), (.5, .82)], RED) + P([(.5, .42), (.6, .5), (.58, .62), (.5, .66)], INK)
                + P([(-.1, .54), (.14, .04), (.5, -.1), (.5, .1), (.22, .22)], '#ff5fae') + P([(.5, -.1), (.92, -.3), (.78, .02), (.5, .12)], INK))
    if kind == 'split':
        zig = [(.52, -.2), (.4, .2), (.6, .42), (.42, .7), (.56, 1.2)]
        return P([(-1.5, -.2)] + zig + [(-1.5, 1.2)], '#1238ff') + P([(2.5, -.2)] + zig + [(2.5, 1.2)], '#ff5200') + ''.join(f'<path fill="none" stroke="{c}" stroke-width="{s}" d="{line([(x * 100, y * 100) for x, y in zig])}"/>' for c, s in ((INK, 20), (BONE, 9)))
    if kind == 'note':
        return P([(.02, .04), (.94, -.04), (1, .7), (.72, 1), (.06, 1)], '#f6cf4a') + P([(1, .7), (.7, .68), (.72, 1)], '#b98a10') + ''.join(P([(.2, y), (x, y - .03), (x, y + .06), (.2, y + .09)], '#152347') for y, x in ((.24, .78), (.46, .78), (.68, .56)))
    if kind == 'horns':
        return P([(.36, 1), (.08, .74), (-.04, .3), (.16, -.12), (.15, .34), (.32, .6), (.42, .62), (.5, .26), (.58, .62), (.68, .6), (.85, .34), (.84, -.12), (1.04, .3), (.92, .74), (.64, 1)], INK) + P([(.34, .72), (.46, .78), (.44, .88), (.35, .82)], '#a24bff') + P([(.66, .72), (.54, .78), (.56, .88), (.65, .82)], '#a24bff')
    raise KeyError(kind)


# ---------------------------------------------------------------- one cap

LOOKS = {                                   # top, dish, front, side, name, edge
    'bone': (BONE, DIM, BONE, GREY, INK, RED),
    'black': ('#3f3f46', '#2b2b30', '#151517', '#050505', BONE, RED),
    'red': (BONE, DIM, RED, '#8d0a1c', BONE, '#8d0a1c'),
    'merged': (BONE, DIM, '#151517', '#050505', BONE, PURPLE),
}


class Shape:
    """Corners of a cap between x0 and x1 with its foot near the bottom of a picture H high."""

    def __init__(self, x0, x1, H, front, depth):
        self.yb, r = H - 7, 13
        self.yf, self.yt = self.yb - front, self.yb - front - depth
        self.a, self.b, self.c, self.d = (x0, self.yb), (x1 - r, self.yb), (x1, self.yb - 21), (x1 - 3, self.yt)
        self.e, self.g, self.h = (x0 + 4 + SX, self.yt), (x0 + 4, self.yf), (x1 - r - 4, self.yf)
        self.hull, self.depth, self.front = [self.a, self.b, self.c, self.d, self.e, self.g], depth, front
        self.mid, self.room = (self.g[0] + self.h[0]) / 2, self.h[0] - self.g[0]
        self.foot = poly([(x0 - 2, self.yb + 2), (x0 + 4, self.yb - 12), (x1 - 4, self.yb - 26), (x1 + 2, self.yb - 21), (x1 - r + 1, self.yb + 3)], INK)

    def lay(self, kind, dark, size):
        """A sign lying on the cap, in the same slant."""
        k = .84
        return f'<g transform="matrix({size/100:.3f} 0 {-SX*k/100:.3f} {self.depth*k/100:.3f} {f(self.mid - size/2 + SX*(1+k)/2)} {f(self.yt + self.depth*(1-k)/2)})">{sign(kind, dark)}</g>'


def outline(s, t, rim=None):
    around = rim or (BONE if t == 'dark' else None)
    return ((f'<path d="{line(s.hull)}Z" fill="{around}" stroke="{around}" stroke-width="10" stroke-linejoin="round"/>' if around else '')
            + f'<path d="{line(s.hull)}Z" fill="{INK}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')


def cap(x0, x1, H, look, label=(), kind=None, front=46, depth=26, mark=None, t='light', colours=None, size=99):
    """Returns (the foot, which stays; the cap, which moves)."""
    top, dish, face, side, ink, edge = LOOKS[look]
    s = Shape(x0, x1, H, front, depth)
    q = lambda u, v: (s.g[0] + s.room * u + SX * (1 - v), s.yt + depth * v)
    seam = BONE if look != 'bone' else INK
    out = [outline(s, t), poly([s.h, s.d, s.c, s.b], side), poly([s.a, s.b, s.h, s.g], face), poly([s.g, s.h, s.d, s.e], top),
           poly([q(.03, .92), q(.965, .92), q(.985, .08), q(.95, .08), q(.925, .78), q(.035, .78)], dish),      # the dish
           f'<path fill="none" stroke="{seam}" stroke-width="2" stroke-linejoin="round" d="{line([s.g, s.h, s.d])}M{f(s.h[0])} {f(s.h[1])}L{f(s.b[0])} {f(s.b[1])}"/>',
           poly([(s.a[0] + .7, s.yb - 5), (s.b[0] - .5, s.yb - 5), s.b, s.a], edge)]
    if kind:
        out.append(s.lay(kind, look == 'black', mark or depth * 1.45))
    tall = (front - 10) / max(1, len(label))
    for i, name in enumerate(label):
        hat = .27 if set(name) & set('ÂĞÖÜİ') else 0       # an accent stands on the capital
        z = min(size, tall / (.859 + hat) * (.82 if len(label) == 1 and not hat else .9), (s.room - 11) / width(name, 1))
        base, mid = s.yf + 2.5 + tall * (i + .5) + z * (.43 + hat / 2), s.mid - 1
        if colours:
            x = mid - width(name, z, 1) / 2
            for n, ch in enumerate(name):
                out.append(word(ch, x, base, z, colours[(n + i) % len(colours)], extra=f'stroke="{INK}" stroke-width="{f(3600/z)}" stroke-linejoin="round" paint-order="stroke"')); x += width(ch, z) + 1
        else:
            out.append(word(name, mid, base, z, ink, 'middle', .3))
    return s.foot, ''.join(out)


FACE = {'wrong': ('#cbb6f6', RED), 'merge': ('#1238ff', '#ff5200'), 'sabah': ('#152347', '#f1ebdd'), 'vorathul': ('#eeb033', '#eeb033')}
NAME = {'wrong': (INK, BONE), 'merge': (BONE, BONE), 'sabah': ('#f6cf4a', '#152347'), 'vorathul': (INK, '#4d10ad')}
TOP = {'wrong': '#f8c3e4', 'merge': '#0c1c8a', 'sabah': '#2a3d6d', 'vorathul': '#f7e6b8'}
RIM = {'wrong': '#ff5fae', 'merge': '#2f63ff', 'sabah': '#f6cf4a', 'vorathul': '#8a3ffc'}


LEVEL = {'wrong': .64, 'sabah': .5}         # how far down the two halves of a name change worlds


def lit(k, x0, x1, t):
    """A video key: its own world shines through the plastic."""
    s = Shape(x0, x1, k.H, k.more['front'], k.more['depth'])
    m, yf, yb, (one, two) = s.mid, s.yf, s.yb, FACE[k.name]
    out = outline(s, t, RIM[k.name]) + poly([s.h, s.d, s.c, s.b], '#0c0c0e') + poly([s.a, s.b, s.h, s.g], two)
    if k.name in LEVEL:
        y, l, q = yf + s.front * LEVEL[k.name], s.g[0] - 4 * LEVEL[k.name], s.h[0] + 4 * LEVEL[k.name]
        tear = [(l, y + 1.5)] + [(l + (q - l) * u, y + v) for u, v in ((.14, -2), (.3, 1.5), (.42, -1), (.61, 2), (.76, -1.5), (.9, 1))] + [(q, y - 1)]
        out += poly([s.g, s.h] + tear[::-1], one) + f'<path fill="none" stroke="{INK}" stroke-width="1.6" d="{line(tear)}"/>'
    elif k.name == 'merge':
        zig = [(m + 2, yf), (m - 5, yf + 14), (m + 4, yf + 29), (m - 4, yf + 44), (m, yb)]
        out += poly([s.g] + zig + [s.a], one) + f'<path fill="none" stroke="{INK}" stroke-width="3" d="{line(zig)}"/>'
    out += poly([s.g, s.h, s.d, s.e], TOP[k.name]) + f'<clipPath id="t"><path d="{line([s.g, s.h, s.d, s.e])}Z"/></clipPath><g clip-path="url(#t)">{s.lay(k.kind, False, 58)}</g>'
    out += f'<path fill="none" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round" d="{line([s.g, s.h, s.d])}M{f(s.h[0])} {f(s.h[1])}L{f(s.b[0])} {f(s.b[1])}"/>'
    n, tall = len(k.label), (s.front - 5) / len(k.label)
    for i, name in enumerate(k.label):
        size = lambda z: sum(z * .3 if ch == '*' else width(ch, z) + .2 for ch in name)
        tail = .16 if 'Ş' in name else 0       # room for the cedilla
        z = min(tall / (.859 + tail) * .88, (s.room - 7) / size(1000) * 1000)
        x, y = m - size(z) / 2, yf + 2.5 + tall * (i + .5) + z * (.43 - tail / 2)
        for ch in name:
            wide = z * .3 if ch == '*' else width(ch, z) + .2
            colour = NAME[k.name][int(i == n - 1)]
            if ch == '*':
                out += poly([(x + wide / 2 + z * (.2 if q % 2 == 0 else .085) * sin(q * pi / 5), y - z * .43 - z * (.2 if q % 2 == 0 else .085) * cos(q * pi / 5)) for q in range(10)], colour)
            else:
                out += word(ch, x, y, z, colour, extra=f'stroke="{INK}" stroke-width="{f(3000/z)}" paint-order="stroke" stroke-linejoin="round"' if k.name == 'merge' else '')
            x += wide
    return s.foot, out


def crack(H, edge, t, wide=1., end=False):
    """The crack along the edge two keys share. Both draw all of it and each picture shows its half, so it closes wherever they meet."""
    pts = [(edge + x, y * H) for x, y in CRACK]
    thin = lambda y: wide * (.5 + .5 * sin(pi * y / H)) * (max(0, 1 - y / H) ** .6 if end else 1)     # each row has its own bite: on a phone they part
    side = lambda s, a, b, o: [(x + s * (a + b * ((i + o) % 2)) * thin(y), y) for i, (x, y) in enumerate(pts)]
    return poly(side(-1, 7, 3, 0) + side(1, 7, 3, 1)[::-1], INK if t == 'light' else BONE) + poly(side(-1, 2.6, 2, 1) + side(1, 2.6, 2, 0)[::-1], RED)


def socket(w, H, t):
    """What a missing cap leaves: the hole and the cross of its switch."""
    yb, x0, x1 = H - 9, 7, w - 7
    hull = [(x0, yb), (x1 - 13, yb), (x1, yb - 26), (x1 - 3, yb - 37), (x0 + 24, yb - 37), (x0 + 1, yb - 10)]
    cx, cy = w / 2 + 2, yb - 18
    return ((f'<path d="{line(hull)}Z" fill="{BONE}" stroke="{BONE}" stroke-width="7" stroke-linejoin="round"/>' if t == 'dark' else '') + f'<path d="{line(hull)}Z" fill="{INK}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            + poly([(x0 + 6, yb - 4), (x0 + 24, yb - 32), (x1 - 9, yb - 32), (x1 - 17, yb - 4)], '#4b4b50') + poly([(x0 + 13, yb - 4), (x0 + 27, yb - 26), (x1 - 13, yb - 26), (x1 - 19, yb - 4)], '#17171a')
            + poly([(cx - 17, cy + 9), (cx - 10, cy - 7), (cx + 18, cy - 7), (cx + 12, cy + 9)], GREY) + poly([(cx - 11, cy + 4), (cx - 9, cy - 1), (cx + 12, cy - 1), (cx + 10, cy + 4)], RED) + poly([(cx - 3, cy + 7), (cx + 1, cy - 5), (cx + 6, cy - 5), (cx + 2, cy + 7)], RED))


def wire(w, H, spark=False):
    cx, cy = w / 2 + 2, H - 27
    path = lambda c, s: f'<path fill="none" stroke="{c}" stroke-width="{s}" stroke-linecap="round" d="M{f(cx+10)} {f(cy-3)}c22 -6 4 -38 -14 -28s2 26 18 8s-12 -26 -4 -36"/>'
    x, y = cx + 10, cy - 60
    return path(INK, 6.5) + path(RED, 3) if not spark else poly([(x - 1, y - 3), (x + 13, y - 15), (x + 7, y - 4), (x + 18, y - 1), (x + 4, y + 5)], '#ffd23a', f'stroke="{INK}" stroke-width="2" stroke-linejoin="round" ')


def spring(x, y, h, n=5):
    zig = f'M{f(x-10)} {f(y)}' + ''.join(f'L{f(x + (10 if i % 2 == 0 else -10))} {f(y - h * (i + .5) / n)}' for i in range(n)) + f'L{f(x)} {f(y-h)}'
    return ''.join(f'<path fill="none" stroke="{c}" stroke-width="{s}" stroke-linejoin="round" d="{zig}"/>' for c, s in ((INK, 7), (BONE, 3)))


# ---------------------------------------------------------------- the keys

class Key:
    def __init__(self, name, units, H, link, alt, look='bone', label=(), kind=None, tilt=0, lift=0, **more):
        self.name, self.w, self.H, self.link, self.alt = name, UNIT[units], H, link, alt
        self.look, self.label, self.kind, self.tilt, self.lift, self.more = look, label, kind, tilt, lift, more
        self.crack, self.at = 0, (0, 0)


def video(name, link, title, label, kind, tilt=0):
    return Key(name, 1.5, 118, 'https://www.youtube.com/watch?v=' + link, f'Music video: {title} Song made with Suno.', label=label, kind=kind, tilt=tilt, front=58, depth=40)


def merged(name, path, *label, tilt=0, sunk=0):
    return Key(name, 1.5, 92, GH + path, f'Merged pull request: {path.replace("/pull/", " #")}.', 'merged', label, 'merged', tilt=tilt, front=44 - sunk, depth=30, mark=34)


KEYS = [[
    Key('harness', 3, 118, 'https://burakerdemci.com', 'Harness engineering: the system around AI coding agents. Context, memory, tools, hooks and checks.', 'red', ('HARNESS',), 'return', front=66, depth=36, mark=64),
    Key('codex-delegate', 1.5, 118, GH + 'BurakErdemci/codex-delegate', 'codex-delegate: one agent plans and reviews, another writes the code.', 'black', ('CODEX-', 'DELEGATE'), 'relay', tilt=-3, front=54, depth=30),
    Key('jarvan-memory', 1.5, 118, GH + 'BurakErdemci/jarvan-memory', 'jarvan-memory: memory that agents keep between sessions.', 'bone', ('JARVAN-', 'MEMORY'), 'layers', front=50, depth=30),
    Key('windows', 2, 118, GH + 'BurakErdemci/claude-windows-computer-use', 'claude-windows-computer-use: Claude uses a Windows desktop.', 'black', ('CLAUDE-WINDOWS-', 'COMPUTER-USE'), 'cursor', front=54, depth=30),
    Key('gone', 1, 118, None, ''),
], [
    Key('gamachine', 2, 97, 'https://gamachine.burakerdemci.com/', 'Gamachine: your AI agents build the game in Unity, then playtest it.', 'black', ('GAMACHINE',), 'robot', front=50, depth=32, mark=48),
    Key('gamachine-code', 1, 97, GH + 'BurakErdemci/gamachine', 'Gamachine, the code.', 'bone', ('CODE',), 'code', front=29, depth=26, mark=44),
    Key('pop-up-racers', 3, 97, 'https://apps.apple.com/app/pop-up-racers/id6848631227', 'Pop-Up Racers on the App Store: a kart race inside a pop-up book.', 'bone', ('POP-UP', 'RACERS'), 'flag'),
    Key('kagit-kart', 2, 97, 'https://burakerdemci.com/kagit-kart/', 'Kâğıt Kart: the first edition of Pop-Up Racers, plays in the browser.', 'bone', ('KÂĞIT KART',), 'play', front=50, depth=32, mark=36, tilt=2.2),
    Key('kagit-kart-code', 1, 97, GH + 'BurakErdemci/kagit-kart', 'Kâğıt Kart, the code. It generates every asset.', 'black', ('CODE',), 'code', front=29, depth=26, mark=44),
], [
    video('wrong', 'sbjLHI8USWg', "You're Absolutely F****** Wrong!!!", ("YOU'RE", 'ABSOLUTELY', 'F****** WRONG!!!'), 'eye'),
    video('merge', 'J37b5WfH-7w', 'Merge Conflict.', ('MERGE', 'CONFLICT'), 'split', 2.6),
    video('sabah', 'j-LT1IEJDvk', 'Her Sabah Baştan.', ('HER SABAH', 'BAŞTAN'), 'note'),
    video('vorathul', 'QUtyszbWdDg', 'Vorathul: Nerfed.', ('VORATHUL:', 'NERFED'), 'horns'),
    Key('workday-loop', 2, 118, 'https://burakerdemci.itch.io/workdayloop', 'Workday Loop, an earlier team project. My part was level design, narrative design and development.', 'bone', ('WORKDAY LOOP',), 'loop', front=38, depth=28, mark=32, tilt=-5, lift=24),
    Key('video-code', 1, 118, GH + 'BurakErdemci/music-video-lab', 'music-video-lab: code and AI agents lock the pictures to the beat.', 'bone', ('VIDEO', 'CODE'), 'code', front=44, depth=26, mark=44),
], [
    merged('unity-mcp-1338', 'CoplayDev/unity-mcp/pull/1338', 'UNITY-MCP', '#1338'), merged('unity-mcp-1337', 'CoplayDev/unity-mcp/pull/1337', 'UNITY-MCP', '#1337'),
    merged('shields', 'badges/shields/pull/12177', 'SHIELDS', tilt=-2.4), merged('nx', 'nrwl/nx/pull/37074', 'NX', sunk=11),
    merged('mudblazor', 'MudBlazor/MudBlazor/pull/13840', 'MUDBLAZOR', tilt=3), merged('insomnia', 'krishhgg/Insomnia/pull/71', 'INSOMNIA'),
]]


def place():
    """Where each key lies on the full page: the crack follows from it, and the moment the blow arrives."""
    y = 60
    for row in KEYS:
        x = (W - sum(k.w for k in row)) / 2
        for k in row:
            k.at = (x + k.w / 2, y + k.H / 2)
            k.crack = 1 if abs(x - W / 2) < 2 else -1 if abs(x + k.w - W / 2) < 2 else 0
            x += k.w
        y += row[0].H


place()


def picture(k, theme, still=''):
    rng, w, H = random.Random(k.name), k.w, k.H
    if k.name == 'gone':
        return svg(w, H, '@media(prefers-reduced-motion:no-preference){.z{animation:z 4.4s step-end infinite}}@keyframes z{0%{opacity:1}31%{opacity:0}33%{opacity:1}35%{opacity:0}61%{opacity:1}64%{opacity:0}67%{opacity:1}72%{opacity:0}74%{opacity:1}}', socket(w, H, theme) + wire(w, H) + f'<g class="z">{wire(w, H, True)}</g>', still)
    x0, x1 = 5 + (9 if k.crack > 0 else 0), w - 4 - (9 if k.crack < 0 else 0)
    out = crack(H, 0 if k.crack > 0 else w, theme, end=k.look == 'merged') if k.crack else ''
    if k.name == 'pop-up-racers':           # the crack goes straight through this one
        m, look = w / 2, dict(front=50, depth=32, mark=64, t=theme, colours=('#3f7fc4', '#6aa84f', '#e2523d', '#f0a92e'))
        out = crack(H, m, theme, 1.35)
        parts = [(cap(5, m - 11, H, k.look, k.label[:1], 'flag', **look), f'rotate(-1.8 {f(m/2)} {H})'), (cap(m + 12, w - 8, H, k.look, k.label[1:], 'flag', **look), f'translate(0 1) rotate(2.6 {f(m*1.5)} {H})')]
    else:
        body = lit(k, x0, x1, theme) if k.name in FACE else cap(x0, x1, H, k.look, k.label, k.kind, t=theme, **k.more)
        parts = [(body, f'translate({f(w/2)} {f(H*.6)}) rotate({k.tilt}) scale(.95) translate({f(-w/2)} {f(-H*.6 - k.lift)})' if k.tilt else '')]
    if k.lift:                              # half sprung: the coil holds it
        out += socket(w, H, theme) + spring(w / 2 + 2, H - 24, 34)
    late, css = hypot(k.at[0] - 482, k.at[1] + 100) / 1900, ''
    lone = rng.choice((rng.uniform(3, 14), rng.uniform(32, 46), rng.uniform(64, 79)))
    for n, ((foot, body), turn) in enumerate(parts):
        out += f'<g transform="{turn}">{"" if k.lift else foot}<g class="c{n}">{body}</g></g>'
        hop, sink = rng.uniform(4, 6.5), 9 if k.lift else 5
        # Three beats of the big key to a round: its blow runs through the row, and once a round somebody unseen types.
        beats = ''.join(f'{b:.2f}%{{transform:none}}{b+1.3:.2f}%{{transform:translateY(-{hop:.1f}px)}}{b+2.7:.2f}%{{transform:translateY(2px)}}{b+4:.2f}%{{transform:none}}' for b in (20, 53.33, 86.67))
        typed = f'{lone:.2f}%{{transform:none}}{lone+.7:.2f}%,{lone+1.6:.2f}%{{transform:translateY({sink}px)}}{lone+2.6:.2f}%{{transform:none}}'
        css += f'@media(prefers-reduced-motion:no-preference){{.c{n}{{animation:c{n} {BEAT*3:.1f}s {late + n*.03:.2f}s infinite}}}}@keyframes c{n}{{0%{{transform:none}}{beats}{typed}100%{{transform:none}}}}'
    return svg(w, H, css, out, still)


def svg(w, H, css, body, still):
    return f'<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}"><style>{css}{still}</style>{body}</svg>'


def debris(theme, still=''):
    """Between the tip of the crack and the first row: the blow goes on, and one cap is still in the air."""
    H, rng = 60, random.Random(6)
    left, right = jag([(470, 0), (442, 13), (452, 23), (414, 40), (412, 60)], 2, .16, 8), jag([(471, 0), (466, 12), (476, 27), (438, 41), (433, 60)], 5, .16, 8)
    out = []
    for a, b, c, col in (((448, 26), (250, 50), (226, 60), INK), ((470, 22), (640, 44), (690, 60), INK), ((440, 32), (316, 52), (296, 60), RED), ((474, 28), (590, 50), (612, 60), RED), ((455, 14), (150, 42), (96, 56), INK), ((480, 12), (740, 38), (790, 54), RED), ((452, 20), (200, 38), (160, 46), RED)):
        out.append(poly([a, ((a[0] + b[0]) / 2 + 9, (a[1] + b[1]) / 2 - 5), b, c, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2 + 4)], col if theme == 'light' or col == RED else BONE))
    out += [poly(left + right[::-1], INK if theme == 'light' else BONE), poly([(x + 5, y) for x, y in left if y > 9] + [(x - 7, y) for x, y in right[::-1] if y > 9], RED)]
    grey = '#dfe5ea' if theme == 'light' else '#2a313c'
    for _ in range(20):
        x, y = rng.uniform(50, 790), rng.uniform(4, 48)
        out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="10" height="10" rx="2" fill="{rng.choice((grey, grey, RED, INK if theme == "light" else BONE))}" transform="rotate({rng.uniform(-60, 60):.0f} {x+5:.0f} {y+5:.0f})"/>')
    css = '@media(prefers-reduced-motion:no-preference){.f{animation:f 4.4s infinite}}@keyframes f{0%,59%{transform:none}65%{transform:translateY(-6px) rotate(6deg)}80%,100%{transform:none}}.f{transform-origin:714px 30px}'
    out.append(f'<g class="f"><g transform="translate(676 4) rotate(17 40 30) scale(.8)">{cap(0, 84, 66, "bone", t=theme, front=26, depth=22)[1]}</g></g>')
    return svg(W, H, css, ''.join(out), still)


def write(folder, theme, still=''):
    folder.mkdir(exist_ok=True)
    (folder / f'debris-{theme}.svg').write_text(debris(theme, still))
    for k in (k for row in KEYS for k in row):
        (folder / f'{k.name}-{theme}.svg').write_text(picture(k, theme, still))


def html():
    def pic(name, alt, extra='', align='absbottom'):     # on a width in between, keys of two heights share a line
        p = f'assets/keys/{name}'
        return (f'<picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="{p}-dark.svg#still"><source media="(prefers-reduced-motion: reduce)" srcset="{p}-light.svg#still">'
                f'<source media="(prefers-color-scheme: dark)" srcset="{p}-dark.svg"><img src="{p}-light.svg" {extra}align="{align}" alt="{alt}"></picture>')
    full = 'width="100%" '
    keys = ''.join((f'<a href="{k.link}">{pic(k.name, k.alt)}</a>' if k.link else pic(k.name, k.alt)) for row in KEYS for k in row)
    return f'<p align="center">{pic("debris", "", full, "top")}{keys}</p>'


if __name__ == '__main__':
    page = Path(__file__).resolve().parents[1] / 'README.md'
    a, b = '<!-- keys -->', '<!-- /keys -->'
    s = page.read_text()
    page.write_text(s[:s.index(a) + len(a)] + '\n' + html() + '\n' + s[s.index(b):])
