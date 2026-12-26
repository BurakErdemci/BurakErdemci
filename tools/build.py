"""Build every picture of the profile, light and dark, from data/contributions.json and tools/kit. Standard library only.

    python3 tools/build.py [calendar.json] [output folder]
"""
from pathlib import Path
import json, sys

from city import W
from page import THEMES, Rip, calendar
import key, keyboard, skyline, worlds
from worlds import BIRDS, BOOK, BOSS, CITY, DESK, END, HARE, MERGE, SABAH, SITE, WRONG

ROOT = Path(__file__).resolve().parents[1]
# name.svg#still is a frame without motion. README.md does not ask for it: with a fixed theme GitHub rewrites every <source> that names a colour scheme, and the still one then wins.
STILL = 'svg:target *{animation:none!important}'
# Pictures are cut where only still things cross, 20 above the torn floors, so none has to carry the world below it.
WRONG, MERGE, SABAH, BOSS, HARE, BIRDS, DESK = (y - 20 for y in (WRONG, MERGE, SABAH, BOSS, HARE, BIRDS, DESK))
CUTS = {'1-city': (CITY, SITE), '2-gamachine': (SITE, BOOK), '3-pop-up-racers': (BOOK, WRONG), '4-absolutely-wrong': (WRONG, MERGE), '5-merge-conflict': (MERGE, SABAH),
        '6-her-sabah-bastan': (SABAH, BOSS), '7-vorathul': (BOSS, HARE), '8-open-source': (HARE, BIRDS), '9-tools': (BIRDS, DESK), '10-desk': (DESK, END)}


def scroll(cal, t, scene, rip):
    S = worlds.Scroll()
    page, fall, css = calendar(cal, rip, t)
    r = scene['rows']
    S.put(CITY, SITE + 10, scene['sky'] + fall + r['row0'] + r['row1'] + scene['man'] + r['row2'], scene['css'] + css)
    worlds.gamachine(S)
    S.put(CITY, SITE, scene['tram'])
    worlds.popup(S); worlds.videos(S); worlds.source(S, t); worlds.tools(S); worlds.desk(S, scene); worlds.bits(S, t)
    return S, {'1-city': page, '10-desk': worlds.foot(cal, t)}


def main(source=ROOT / 'data/contributions.json', out=ROOT / 'assets'):
    cal = json.loads(Path(source).read_text())['data']['user']['contributionsCollection']['contributionCalendar']
    out = Path(out); out.mkdir(exist_ok=True)
    scene, rip = skyline.scene(cal), Rip(worlds.LEFT, worlds.RIGHT)
    for theme, t in THEMES.items():
        (out / f'0-key-{theme}.svg').write_text(key.picture(theme, STILL))
        keyboard.write(out / 'keys', theme, STILL)
        S, pages = scroll(cal, t, scene, rip)
        for name, (y0, y1) in CUTS.items():
            under, over = S.cut(y0, y1, False), S.cut(y0, y1, True)
            css = ''.join(dict.fromkeys(c for _, c in under + over if c))
            # Stretch to the box it is given: a scaled page may round a height, and a letterbox would show as a line.
            svg = (f'<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y1-y0}" viewBox="0 {y0} {W} {y1-y0}" preserveAspectRatio="none"><style>{css}{STILL}</style>'
                   f'<clipPath id="rip"><path d="{rip.path()}"/></clipPath>{pages.get(name, "")}<g clip-path="url(#rip)">{"".join(s for s, _ in under)}{rip.lips(t, y0, y1)}</g>{"".join(s for s, _ in over)}</svg>')
            (out / f'{name}-{theme}.svg').write_text(svg)


if __name__ == '__main__':
    main(*sys.argv[1:])
