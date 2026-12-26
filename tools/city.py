"""The contribution calendar as a city. Standard library only.

A building is a week, its seven storeys are the days (Sunday at the foot), and one lit window is one
contribution. Nothing is lit that was not worked. Only past 16,000 one light stands for 2, 5, 10...
contributions, and the tram says so.
"""
from datetime import date, timedelta
from math import ceil, hypot
import random

INK, RED, BONE = '#0A0A0A', '#E8001C', '#F4F1EA'
W, VX, VY = 846, 430, 330          # picture width and the one vanishing point
ROWS = (                            # far to near: buildings, cell, share of depth, facade, side, roof, ledge
    dict(n=17, cell=(4.9, 6.1), deep=.075, faces=('#1d1d21', '#232327', '#17171a'), side=INK, roof='#4b4b50', ledge='#0A0A0A', tall=400),
    dict(n=18, cell=(8.2, 9.2), deep=.125, faces=('#3a3a40', '#44444a', '#303035'), side='#131316', roof='#9d9b96', ledge='#1a1a1e', tall=132),
    dict(n=18, cell=(11.0, 11.4), deep=.13, faces=('#17171a', '#202024', '#111113'), side=INK, roof='#4b4b50', ledge='#000', tall=112),
)
EDGE = 42                           # left and right of the city, behind the torn paper: no light may stand there
STREET = 720                        # where the nearest houses stand


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.') if abs(v) > .04 else '0'


def poly(points, fill, extra=''):
    return f'<path fill="{fill}" {extra}d="M' + ' '.join(f'{f(x)} {f(y)}' for x, y in points) + 'Z"/>'


def back(x, y, k):
    """The same point, a share k of the way to the vanishing point."""
    return x + (VX - x) * k, y + (VY - y) * k


def read(calendar):
    """Check the calendar and hand back [(date, count) * 7] per week. Days that do not exist are None."""
    total, weeks, last = calendar['totalContributions'], [], None
    if type(total) is not int or total < 0 or not 52 <= len(calendar['weeks']) <= 54:
        raise ValueError('Expected a year of weeks and a total')
    for week in calendar['weeks']:
        row = [None] * 7
        for day in week['contributionDays']:
            stamp, count = date.fromisoformat(day['date']), day['contributionCount']
            if type(count) is not int or count < 0 or (last and stamp != last + timedelta(days=1)):
                raise ValueError('Bad count or a gap in the dates')
            row[(stamp.weekday() + 1) % 7], last = (stamp, count), stamp
        weeks.append(row)
    if sum(d[1] for w in weeks for d in w if d) != total:
        raise ValueError('The days do not add up to the total')
    return total, weeks


class Block:
    """One week. Storeys hold as many rows of windows as their lights need."""

    def __init__(self, days, unit, row, stretch, full=0.):
        self.days, self.row = days, ROWS[row]
        self.lights = [ceil(d[1] / unit) if d else 0 for d in days]
        self.sum = sum(self.lights)
        rng = random.Random(str(next(d[0] for d in days if d)))
        self.style = rng.choice(((.62, .62), (.8, .5), (.46, .74), (.62, .62)))
        self.cw, self.ch = (v * stretch * rng.uniform(*(((.95, 1.06), (.84, 1.16), (.86, 1.3))[row])) for v in self.row['cell'])
        self.tone = rng.choice(self.row['faces'])
        # A crowded year builds higher and leaves fewer windows dark, so that the panes stay as large as they can.
        self.dark = 1.3 - .17 * full
        aim = rng.uniform(*((2.9 + 1.1 * full, 3.9 + 1.1 * full), (1.2, 2.1), (1.3, 2.5))[row])       # height over width
        self.cols = min(range(4 if row else 5, 40), key=lambda c: abs(self.count(c) * self.ch / (c * self.cw) - aim))
        self.rows = [self.floor(n, self.cols) for n in self.lights]
        self.gap = self.ch * .34
        self.w = self.cols * self.cw + self.cw
        self.h = sum(self.rows) * self.ch + 7 * self.gap

    def floor(self, n, cols):
        return max(1, ceil(n * self.dark / cols))

    def count(self, cols):
        return sum(self.floor(n, cols) for n in self.lights) + 7 * .34


def plan(weeks, unit, full):
    """Quiet weeks stand in front, busy ones behind, so no year can hide its own lights. Dates run left to right."""
    order = sorted(range(len(weeks)), key=lambda i: (sum(d[1] for d in weeks[i] if d), i))
    n2, n1 = ROWS[2]['n'], ROWS[1]['n']
    groups = [sorted(order[n2 + n1:]), sorted(order[n2:n2 + n1]), sorted(order[:n2])]
    rows, top = [None] * 3, [STREET + 4] * W
    for r in (2, 1, 0):
        def fits(stretch):
            blocks = [Block(weeks[i], unit, r, stretch, full) for i in groups[r]]
            return blocks, sum(b.w for b in blocks) <= (748, 590, 716)[r] and max(b.h for b in blocks) <= ROWS[r]['tall']
        lo, hi = .1, 1.6
        for _ in range(16):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fits(mid)[1] else (lo, mid)
        blocks = fits(lo)[0]
        spare, rng, x = W - 2 * EDGE - sum(b.w for b in blocks), random.Random(41 + r), EDGE
        share = [.35 + rng.random() for _ in range(len(blocks) + 1)]
        for b, s in zip(blocks, share):
            x += spare * s / sum(share)
            b.x, x = x, x + b.w
        for b in blocks:
            a, z = max(0, int(b.x - 2)), min(W, int(b.x + b.w + 3))
            b.foot = STREET if r == 2 else min(top[a:z]) - 3
            b.top = b.foot - b.h
        near = list(top)
        for b in blocks:            # what the row behind has to clear: roof, depth and the things on it
            x0, y0 = back(b.x, b.top, b.row['deep']); x1, _ = back(b.x + b.w, b.top, b.row['deep'])
            for px in range(max(0, int(min(b.x, x0)) - 1), min(W, int(max(b.x + b.w, x1)) + 2)):
                near[px] = min(near[px], b.top - 9, y0 - 7)
        top, rows[r] = near, blocks
    return rows


def windows(b, rng, unlit, lit):
    """Every cell of the facade. Returns nothing; files the lit ones by kind."""
    y = b.foot
    b.zones = []
    for d, (day, n, rows) in enumerate(zip(b.days, b.lights, b.rows)):
        y -= b.gap / 2
        cells = [(c, k) for k in range(rows) for c in range(b.cols)]
        rng.shuffle(cells)
        ww, hh = b.cw * b.style[0], b.ch * b.style[1]
        for i, (c, k) in enumerate(cells if day else []):
            x0, y0 = b.x + b.cw * (c + .5) + (b.cw - ww) / 2, y - b.ch * (k + 1) + (b.ch - hh) / 2
            kind = unlit if i >= n else lit['week' if 0 < d < 6 else 'end']
            kind.append((x0, y0, ww, hh))
        b.zones.append((y - rows * b.ch, y))
        y -= rows * b.ch + b.gap / 2


def panes(cells, colour, kind='w'):
    """Windows as strokes: along a row only the step to the next one is written. A third of the size of boxes."""
    out, rows = [], {}
    for x, y, w, h in cells:
        rows.setdefault((round(w, 1), round(h, 2)), {}).setdefault(round(y + h / 2, 1), []).append(x)
    for (w, h), lines in rows.items():
        d = []
        for y, xs in lines.items():
            at = None
            for x in sorted(xs):
                x = round(x, 1)
                d.append(f'M{f(x)} {f(y)}h{f(w)}' if at is None else f'm{f(round(x - at, 1))} 0h{f(w)}')
                at = round(x + w, 1)
        out.append(f'<path class="{kind}" stroke="{colour}" stroke-width="{h:g}" d="{"".join(d)}"/>')
    return ''.join(out)


def clutter(b, rng, r):
    """Roof things: tanks, masts, a lift house. Istanbul keeps its roofs busy."""
    out, k, s = [], b.row['deep'], (.62, 1, 1.25)[r]
    def seat(u, v):
        return back(b.x + b.w * u, b.top, k * v)
    for u in rng.sample((.16, .34, .52, .7, .86), 2 if r else 3):
        x, y = seat(u, rng.uniform(.35, .7)); kind = rng.random()
        if kind < .4:
            w, h = 7 * s, 8 * s
            out.append(f'<path fill="{INK}" d="M{f(x-w/2)} {f(y)}h1.2v-{f(h*.5)}h{f(w-2.4)}v{f(h*.5)}h1.2v-{f(h*1.3)}l-{f(w/2)} -{f(h*.32)}l-{f(w/2)} {f(h*.32)}z"/>')
        elif kind < .72:
            w, h = 11 * s, 6 * s
            out.append(f'<path fill="{INK}" d="M{f(x-w/2)} {f(y)}v-{f(h)}h{f(w)}v{f(h)}z"/><path fill="{b.row["roof"]}" d="M{f(x-w/2)} {f(y-h)}h{f(w)}v-1.4h-{f(w)}z"/>')
        else:
            h = 17 * s
            out.append(f'<path stroke="{INK}" stroke-width="{f(1.3*s)}" fill="none" d="M{f(x)} {f(y)}v-{f(h)}M{f(x-4*s)} {f(y-h*.86)}h{f(8*s)}M{f(x-3*s)} {f(y-h*.66)}h{f(6*s)}"/>')
    return ''.join(out)


def crown(b, hot):
    """The busiest week wears setbacks and a mast."""
    x, y, w = b.x + b.w / 2, b.top, b.w
    return (poly([(x-w*.36, y+1), (x-w*.36, y-13), (x+w*.36, y-13), (x+w*.36, y+1)], b.tone)
            + poly([(x-w*.2, y-12), (x-w*.2, y-25), (x+w*.2, y-25), (x+w*.2, y-12)], b.tone)
            + f'<path fill="{b.row["roof"]}" d="M{f(x-w*.36)} {f(y-13)}h{f(w*.72)}v-2h-{f(w*.72)}zM{f(x-w*.2)} {f(y-25)}h{f(w*.4)}v-2h-{f(w*.4)}z"/>'
            + f'<path fill="none" stroke="{INK}" stroke-width="2.4" d="M{f(x)} {f(y-26)}v-52M{f(x-8)} {f(y-44)}h16M{f(x-5)} {f(y-56)}h10"/>')


def hipped(b):
    return int(b.x * 7) % 5 < 2


def body(b, rng, r):
    k, x0, x1, y0, y1 = b.row['deep'], b.x, b.x + b.w, b.top, STREET + 30
    out = []
    left = (x0 + x1) / 2 < VX           # the side that looks at the middle of the picture
    e = x1 if left else x0
    if (left and x1 < VX - 4) or (not left and x0 > VX + 4):
        bx, by = back(e, y0, k)
        out.append(poly([(e, y0), (bx, by), (bx, y1), (e, y1)], b.row['side']))
        # Dark sides carry string courses, never windows: a window would have to be true.
        if abs(bx - e) > 5:
            out.append(f'<path stroke="{b.tone}" stroke-width=".9" fill="none" d="' + ''.join(
                f'M{f(e)} {f(z)}L{f(bx)} {f(back(e, z, k)[1])}' for z, _ in b.zones) + '"/>')
    if y0 > VY + 6:
        a, c = back(x0, y0, k), back(x1, y0, k)
        out.append(poly([(x0, y0), a, c, (x1, y0)], b.row['roof']))
        q, s = back(x0 + 3, y0, k * .22), back(x1 - 3, y0, k * .22)
        t, u = back(x0 + 3, y0, k * .86), back(x1 - 3, y0, k * .86)
        out.append(poly([q, t, u, s], ('#33333a', '#77756f', '#2a2a2f')[r]))
    if r == 2 and hipped(b):
        a, z = (x0 - 3, y0 + 2), (x1 + 3, y0 + 2)
        g, h = back(*a, k), back(*z, k)
        up = b.w * .3
        t, u = back(x0 + up, y0 - 17, k * .5), back(x1 - up, y0 - 17, k * .5)
        out.append(poly([a, g, t], '#5a0711') + poly([z, h, u], '#5a0711') + poly([a, t, u, z], '#b30a1b')
                   + f'<path stroke="{INK}" stroke-width=".9" fill="none" d="' + ''.join(
                       f'M{f(a[0] + (z[0]-a[0])*i/7)} {f(a[1])}L{f(t[0] + (u[0]-t[0])*i/7)} {f(t[1])}' for i in range(8)) + f'M{f(t[0])} {f(t[1])}H{f(u[0])}"/>')
    else:
        out.append(clutter(b, rng, r))
    out.append(f'<path fill="{b.tone}" stroke="{INK}" stroke-width="{(.8, 1.4, 1.6)[r]}" d="M{f(x0)} {f(y0)}H{f(x1)}V{f(y1)}H{f(x0)}z"/>')
    out.append(f'<path fill="{b.row["ledge"]}" d="' + ''.join(f'M{f(x0)} {f(z-b.gap*.5-.5)}H{f(x1)}v1.1H{f(x0)}z' for z, _ in b.zones[:-1]) + '"/>')
    if not (r == 2 and hipped(b)):
        out.append(f'<path fill="{b.row["roof"]}" d="M{f(x0-1.5)} {f(y0-2.4)}H{f(x1+1.5)}v2.6H{f(x0-1.5)}z"/>')
    return ''.join(out)


def city(calendar):
    """All there is to draw, from the back to the front, as named SVG strings, plus what others need to know."""
    total, weeks = read(calendar)
    unit = next(u for u in (1, 2, 5, 10, 20, 50, 100, 1000) if total / u <= 16000)
    full = min(1, max(0, (total / unit - 4000) / 6000))
    rows, rng = plan(weeks, unit, full), random.Random(7)
    best = max((d for w in weeks for d in w if d), key=lambda d: d[1])
    out, shown, hot = {}, 0, None
    for r, blocks in enumerate(rows):
        unlit, lit, layer = [], {'week': [], 'end': []}, []
        for b in blocks:
            windows(b, rng, unlit, lit)
        for b in sorted(blocks, key=lambda b: -abs(b.x + b.w / 2 - VX)):
            layer.append(body(b, rng, r))
        for x, y in ((-6, blocks[0].top + (26, 14, -8)[r]), (W - EDGE - 10, blocks[-1].top + (18, -9, 12)[r])):
            layer.insert(0, f'<path fill="{ROWS[r]["faces"][2]}" stroke="{INK}" stroke-width="1.4" d="M{f(x)} {f(y)}h{EDGE + 18}V{STREET + 30}h-{EDGE + 18}z"/><path fill="{ROWS[r]["roof"]}" d="M{f(x)} {f(y-2)}h{EDGE + 19}v2.4h-{EDGE + 19}z"/>')
        for b in blocks:
            if best in b.days and best[1]:
                y0, y1 = b.zones[b.days.index(best)]
                hot = dict(x=b.x + b.w / 2, y=(y0 + y1) / 2, x0=b.x, x1=b.x + b.w, y0=y0, y1=y1, day=best[0], count=best[1], top=b.top)
                layer.append(crown(b, hot))
        shown += len(lit['week']) + len(lit['end'])
        if hot and r == 0:                      # the best day of the year is red hot
            layer.append(f'<path fill="{RED}" d="M{f(hot["x0"]+1)} {f(hot["y0"]-1)}H{f(hot["x1"]-1)}V{f(hot["y1"]+1)}H{f(hot["x0"]+1)}z"/>')
            inside = lambda c: hot['x0'] < c[0] < hot['x1'] and hot['y0'] - .5 <= c[1] < hot['y1'] + .5
            layer.append(panes([c for c in unlit if inside(c)], '#8d0a1c', 'u'))
            unlit = [c for c in unlit if not inside(c)]
        layer.append(panes(unlit, ("#0A0A0A", "#19191c", "#2b2b30")[r], 'u'))
        for name, colour in (('week', BONE), ('end', '#ff2a3f' if r else RED)):
            cells = lit[name]
            part = [cells[i::9] for i in range(9)]
            if r == 0 and hot and name == 'end' and (hot['day'].weekday() + 1) % 7 in (0, 6):
                layer.append(panes([c for c in cells if inside(c)], BONE)); part = [[c for c in p if not inside(c)] for p in part]
            layer.append(panes([c for p in part[3:] for c in p], colour))
            layer += [panes(part[i], colour, f'w tw{i}') for i in (0, 1, 2) if part[i]]
        out[f'row{r}'] = '\n'.join(layer)
    if shown != sum(ceil(d[1] / unit) for w in weeks for d in w if d):
        raise ValueError('A light is missing')
    return dict(layers=out, total=total, unit=unit, rows=rows, hot=hot, lights=shown)


def roofs(rows):
    """Where he can run: the roof edges of the middle row, left to right."""
    return [(b.x, b.x + b.w, back(b.x, b.top, b.row['deep'] * .45)[1]) for b in rows[1]]
