"""GitHub's page as a thing that tears: the rip, its torn lips, and the bits that fall in."""
from datetime import date
import random
from city import f, INK, BONE, RED

THEMES = {
    'light': dict(page='#ffffff', lip='#dfe5ea', fibre='#b9c2cb', line='#d1d9e0', text='#1f2328', sub='#59636e', link='#0969da',
                  levels=('#ebeef1', '#aceebb', '#4ac26b', '#2da44e', '#116329'), button='#f6f8fa', green='#1f883d'),
    'dark': dict(page='#0d1117', lip='#c9d1d9', fibre='#6e7681', line='#3d444d', text='#f0f6fc', sub='#9198a1', link='#4493f8',
                 levels=('#1b222b', '#033a16', '#196c2e', '#2ea043', '#56d364'), button='#212830', green='#238636'),
}


def jag(points, seed, rough=.17, least=9):
    """Tear a straight run into shards. The corners given stay where they are."""
    rng, out = random.Random(seed), [points[0]]
    def cut(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        size = (dx * dx + dy * dy) ** .5
        if size < least * 2:
            out.append(b); return
        t, s = rng.uniform(.32, .68), rng.uniform(-rough, rough) * min(size, 90)
        m = (a[0] + dx * t - dy / size * s, a[1] + dy * t + dx / size * s)
        cut(a, m); cut(m, b)
    for a, b in zip(points, points[1:]):
        cut(a, b)
    return out


def line(points):
    return 'M' + ' '.join(f'{f(x)} {f(y)}' for x, y in points)


class Rip:
    """Left and right edge from the point under the key to the point where the page is whole again."""

    def __init__(self, left, right):
        self.left, self.right = jag(left, 3), jag(right, 8)

    def path(self):
        return line(self.left + self.right[::-1]) + 'Z'

    def lips(self, t, y0=0, y1=1e9):
        """Drawn inside the rip, over the world: a hard shadow, then the torn thickness of the paper."""
        out = []
        for edge, side, seed in ((self.left, 1, 5), (self.right, -1, 6)):
            rng = random.Random(seed)
            rows = [((x, y), (x + side * rng.uniform(9, 19), y + rng.uniform(6, 13)), (x + side * rng.uniform(1.5, 7.5), y + rng.uniform(-1, 5))) for x, y in edge]
            near = [i for i, (e, _, _) in enumerate(rows) if y0 - 60 < e[1] < y1 + 60]
            rows = rows[max(0, near[0] - 1):near[-1] + 2]
            edge, deep, lip = (list(v) for v in zip(*rows))
            out.append(f'<path fill="{INK}" d="{line(edge + deep[::-1])}Z"/>')
            out.append(f'<path fill="{t["lip"]}" d="{line(edge + lip[::-1])}Z"/>')
            out.append(f'<path fill="none" stroke="{t["fibre"]}" stroke-width="1" d="{line(edge)}"/>')
        return ''.join(out)


LEVEL = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2, 'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def across(edge, y):
    """x of an edge at height y. Shards can overhang, so take the crossing nearest the page."""
    hits = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(edge, edge[1:]) if a[1] != b[1] and min(a[1], b[1]) <= y <= max(a[1], b[1])]
    return hits or [edge[0][0]]


def calendar(cal, rip, t, top=-44):
    """GitHub's own chart, square by square, and the rip through the middle of it. (on the page, falling into the city, css)"""
    rng, page, fall, css = random.Random(5), [], [], []
    page.append(f'<text x="3" y="{top-14}" font-family="{FONT}" font-size="16" fill="{t["text"]}">{cal["totalContributions"]:,} contributions in the last year</text>')
    n = 0
    for i, week in enumerate(cal['weeks']):
        for day in week['contributionDays']:
            row = (date.fromisoformat(day['date']).weekday() + 1) % 7
            x, y, c = i * 16 + 1, top + row * 16, t['levels'][LEVEL[day['contributionLevel']]]
            near = min(min(across(rip.left, y + 6 + d)) - x - 12 for d in (-8, 0, 8)) if x < 482 else min(x - max(across(rip.right, y + 6 + d)) for d in (-8, 0, 8))
            if near > 1:
                k = max(0, 1 - near / 46) ** 2          # the last ones already hang loose
                turn, dx, dy = rng.uniform(-38, 38) * k, rng.uniform(-3, 3) * k, rng.uniform(0, 7) * k
                page.append(f'<rect x="{f(x+dx)}" y="{f(y+dy)}" width="12" height="12" rx="2" fill="{c}"' + (f' transform="rotate({f(turn)} {x+6} {y+6})"' if abs(turn) > .5 else '') + '/>')
            elif near < -14 and rng.random() < .23:
                d, late, far, spin = rng.uniform(5, 9), rng.uniform(0, 9), rng.uniform(150, 330), rng.choice((-1, 1)) * rng.uniform(200, 520)
                rest = rng.uniform(.1, .8)
                fall.append(f'<g transform="translate({x+6} {y+14})"><rect class="s s{n}" x="-6" y="-6" width="12" height="12" rx="2" fill="{c}" stroke="{INK}" stroke-width=".8"/></g>')
                css.append(f'.s{n}{{--y:{far:.0f}px;--r:{spin:.0f}deg;transform:translateY({far*rest:.0f}px) rotate({spin*rest:.0f}deg);animation-duration:{d:.1f}s;animation-delay:-{late:.1f}s}}')
                n += 1
    style = ('@media(prefers-reduced-motion:no-preference){.s{animation-name:drop;animation-timing-function:cubic-bezier(.5,.1,.9,.8);animation-iteration-count:infinite}}'
             f'@keyframes drop{{0%{{transform:none}}82%{{fill:{BONE}}}96%{{opacity:1}}100%{{transform:translateY(var(--y)) rotate(var(--r)) scale(.3);opacity:0;fill:{BONE}}}}}' + ''.join(css))
    return ''.join(page), ''.join(fall), style
