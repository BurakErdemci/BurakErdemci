"""The first screen: the drawing of round one, and what happens before and after the finger lands."""
from math import hypot
from pathlib import Path
import random, re

KIT = Path(__file__).parent / 'kit'
PIVOT = (493, 372)
BEAT = 4.4                          # seconds from one press to the next; it rests with the finger on the key

CSS = '''@media(prefers-reduced-motion:no-preference){
.hand,.button,.spark,.burst,.crack,.man,.nt,.nb,.fly{animation:%(t)ss infinite;transform-origin:%(x)spx %(y)spx}.q{animation:%(t)ss infinite}
.hand{animation-name:hand}.button{animation-name:button}.spark{animation-name:spark}.burst{animation-name:burst}.crack{animation-name:crack}
.man{animation-name:man}.nt{animation-name:nt}.nb{animation-name:nb}.q{animation-name:q}.fly{animation-name:fly;animation-timing-function:linear}}
@keyframes hand{0%%,42%%{transform:translateY(5px);animation-timing-function:cubic-bezier(.3,0,.2,1)}53%%,57%%{transform:translateY(-30px) rotate(-1.5deg);animation-timing-function:cubic-bezier(.8,0,1,.7)}60%%{transform:translateY(8px)}64%%,100%%{transform:translateY(5px)}}
@keyframes button{0%%,42%%{transform:translateY(5px)}48%%,59%%{transform:translateY(-3px)}60%%{transform:translateY(9px)}64%%,100%%{transform:translateY(5px)}}
@keyframes spark{0%%,59.5%%{transform:scale(.3);opacity:0}60%%{transform:scale(.8);opacity:1}63%%{transform:scale(1.32)}67%%{transform:scale(1.4);opacity:1}69%%,100%%{transform:scale(1.45);opacity:0}}
@keyframes burst{0%%,40%%{transform:none;animation-timing-function:ease-in-out}58%%{transform:scale(.93);animation-timing-function:cubic-bezier(.1,.8,.3,1)}62%%{transform:scale(1.045)}74%%,100%%{transform:none}}
@keyframes crack{0%%,40%%{transform:none;animation-timing-function:ease-in-out}58%%{transform:scale(.95,1);animation-timing-function:cubic-bezier(.1,.8,.3,1)}62%%{transform:scale(1.03,1)}74%%,100%%{transform:none}}
@keyframes man{0%%,42%%,72%%,100%%{transform:none}54%%{transform:translateY(-3px)}60%%{transform:translateY(3px)}}
@keyframes nt{0%%,42%%{transform:none}58%%{transform:translate(-3px,3px)}61.5%%{transform:translate(9px,-7px)}70%%,100%%{transform:none}}
@keyframes nb{0%%,42%%{transform:none}58%%{transform:translate(5px,-5px)}62%%{transform:translate(-12px,8px)}72%%,100%%{transform:none}}
@keyframes q{0%%,59%%,78%%,100%%{translate:0 0}64%%{translate:0 var(--h)}72%%{translate:0 2px}}
@keyframes fly{0%%{opacity:0;transform:translate(0,0)}60%%{opacity:0;transform:none}61%%{opacity:1}100%%{opacity:0;transform:translate(var(--x),var(--y)) rotate(var(--r))}}'''


def picture(theme, still=''):
    s = (KIT / f'key-{theme}.svg').read_text()
    head, body = s.split('</style>', 1)
    body = re.sub(r'^(<path[^>]*/>)(<path[^>]*/>)(<path[^>]*/>)', lambda m: ''.join(f'<g class="burst">{m[i]}</g>' for i in (1, 2, 3)), body)
    # The two halves of the name slip against each other along the crack.
    body = body.replace('<g transform="" clip-path="url(#top)">', '<g class="nt"><g clip-path="url(#top)">', 1).replace('<use href="#type"/></g>', '<use href="#type"/></g></g>', 1)
    body = body.replace('<g transform="" clip-path="url(#bottom)">', '<g class="nb"><g clip-path="url(#bottom)">', 1).replace('<use href="#type" transform="translate(-12 10)"/></g>', '<use href="#type" transform="translate(-12 10)"/></g></g>', 1)
    # Everything from the page crack to the squares opens with the blow.
    b = body.index('<g transform="" class="chips">')
    start = body.rindex('</g><path', 0, b) + 4
    body = body[:start] + '<g class="crack">' + body[start:b] + '</g>' + body[b:]
    body = body.replace('<g transform="" clip-path="url(#torso)">', '<g class="man" clip-path="url(#torso)">')

    def hop(m):
        x, y = float(m[1]), float(m[2])
        d = hypot(x - PIVOT[0], (y - PIVOT[1]) * 1.6)
        return m[0].replace('<rect', f'<rect class="q" style="--h:{-max(3, 26 - d * .045):.0f}px;animation-delay:{d / 2600:.2f}s"', 1)
    body = re.sub(r'<rect x="([\d.]+)" y="([\d.]+)" width="12"[^>]*/>', hop, body)
    # Some of the squares do not come back.
    rng, grey = random.Random(4), '#dfe5ea' if theme == 'light' else '#2a313c'
    fly = ''
    for i in range(16):
        x, y = rng.uniform(300, 660), rng.uniform(330, 372)
        dx, dy = (x - PIVOT[0]) * rng.uniform(.5, 1.3), rng.uniform(-120, 70)
        fly += (f'<rect class="fly" opacity="0" x="{x:.0f}" y="{y:.0f}" width="11" height="11" rx="2" fill="{rng.choice([grey, grey, "#E8001C", "#F4F1EA" if theme == "dark" else "#0A0A0A"])}"'
                f' style="--x:{dx:.0f}px;--y:{dy:.0f}px;--r:{rng.uniform(-400, 400):.0f}deg;transform-origin:{x+5:.0f}px {y+5:.0f}px"/>')
    body = body.replace('<g transform="" class="hand">', fly + '<g transform="" class="hand">')
    style = CSS % dict(t=BEAT, x=PIVOT[0], y=PIVOT[1])
    return '<svg id="still" xmlns="http://www.w3.org/2000/svg" width="846" height="480" viewBox="0 -6 846 480" preserveAspectRatio="none"><style>' + style + still + '</style>' + body

