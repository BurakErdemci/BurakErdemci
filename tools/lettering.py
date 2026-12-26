"""Anton as outlines, so that no picture depends on a font."""
import json
from pathlib import Path
from city import f

TYPE = json.loads((Path(__file__).parent / 'kit/type.json').read_text())


def width(text, size, track=0):
    return sum(TYPE[c][0] * size / 1000 + track for c in text) - track


def word(text, x, y, size, fill, anchor='start', track=0, extra='', sx=1):
    """`y` is the baseline; `sx` squeezes. Capitals are .859 of the size high."""
    x -= width(text, size, track) * sx * {'start': 0, 'middle': .5, 'end': 1}[anchor]
    k, out = size / 1000, []
    for c in text:
        if TYPE[c][1]:
            out.append(f'<path transform="matrix({k*sx:.4f} 0 0 {k:.4f} {f(x)} {f(y)})" d="{TYPE[c][1]}"/>')
        x += (TYPE[c][0] * k + track) * sx
    return f'<g fill="{fill}" {extra}>' + ''.join(out) + '</g>'
