"""Pack the pictures the page is built from: python pack.py <rendered layers> <opening film> <clip frame>, or pack.py strips, or
pack.py poses <opening film>.

Offline, needs Pillow and numpy. The layers come from the opening film's own sets, seen by a camera of
this page; the nightly run never needs this file, only what it wrote to tools/kit."""
from pathlib import Path
import io, json, sys
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / 'kit'
META = {}
# Strips for the neighbours: what a picture still shows past a cut, so that none has to carry the whole world next door.
# name, suffix, page y of the picture, its scale, first and last page y of the strip
STRIPS = (('site', 'tail', 766, 1, 1258, 1328), ('book', 'tail', 1246, 1, 1698, 1756),
          ('sweet', 'tail', 1692, 1.125, 1878, 1935), ('wrong', 'tail', 1692, 1.125, 1878, 1935), ('blue2', 'tail', 1890, 1, 2078, 2130), ('orange2', 'tail', 1886, .93, 2078, 2130),
          ('sabah', 'tail', 2060, 1, 2278, 2334), ('boss', 'tail', 2262, .84, 2478, 2534), ('ravens', 'tail', 2782, 1, 3098, 3150), ('terrace', 'tail', 2598, 1, 3098, 3150))


def save(name, im, q=84, trim=True, at=(0, 0), scale=2):
    """Trim, keep where it sat (page px) and take whichever encoding is smaller."""
    if trim:
        box = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
        im = im.crop(box); at = (at[0] + box[0] / scale, at[1] + box[1] / scale)
    best = None
    for o in (dict(quality=q), dict(lossless=True, quality=90)):
        b = io.BytesIO(); im.save(b, 'WEBP', method=6, **o)
        if best is None or b.tell() < len(best): best = b.getvalue()
    (OUT / f'{name}.webp').write_bytes(best)
    META[name] = [round(at[0], 1), round(at[1], 1), round(im.width / scale, 1), round(im.height / scale, 1)]
    print(name, im.size, len(best) // 1024, 'KB')


def strips():
    for n, tag, y, k, a, b in STRIPS:
        im, (ax, ay, w, h) = Image.open(OUT / f'{n}.webp').convert('RGBA'), META[n]
        s = im.height / h; r0, r1 = max(0, round(((a - y) / k - ay) * s)), min(im.height, round(((b - y) / k - ay) * s))
        name = f'{n}-{tag}'
        save(name, im.crop((0, r0, im.width, r1)), 80, False)
        META[name] = [ax, round(ay + r0 / s, 2), w, round((r1 - r0) / s, 2)]
    (OUT / 'kit.json').write_text(json.dumps(META, indent=1))


def load(p): return Image.open(p).convert('RGBA')
def poses():
    """His poses, 2x of the height they are shown at. Needs the film as argument 2."""
    sys.argv = [sys.argv[0], sys.argv[2]]
    import runner
    def file(n, im, pivot):
        save('him-' + n, im, 82, False); META['him-' + n] = [round(-pivot[0], 1), round(-pivot[1], 1), im.width / 2, im.height / 2]
    runner.poses({'leap-fall': (128, 1), 'stomp-hit': (96, 1), 'leap-tuck': (96, 1), 'stomp-up': (96, 1), 'run-side-7': (92, 1), 'face-up': (92, 1), 'stomp-proud': (104, 1),
                  'drive-side-1': (118, 0), 'drive-side-2': (118, 0), 'drive-back-0': (118, 0)}, file)


def fit(im, w): return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)

if sys.argv[1:] == ['strips']:
    META = json.loads((OUT / 'kit.json').read_text()); strips(); sys.exit()
if sys.argv[1] == 'poses':
    META = json.loads((OUT / 'kit.json').read_text()); poses(); (OUT / 'kit.json').write_text(json.dumps(META, indent=1)); sys.exit()
LAY, FILM, FRAME = map(Path, sys.argv[1:4])

# Gamachine: one set, five pictures on its wall.
site = load(LAY / 'site0.png'); save('site', site)
X, Y, R, B = 150, 220, 1000, 770
for i in range(1, 5):
    save(f'wall{i}', load(LAY / f'site{i}.png').crop((X, Y, R, B)), 78, False, (X / 2, Y / 2))

# Pop-Up Racers: the book, and one lap of the karts as a flip book of what differs from the empty track.
base = load(LAY / 'pbase.png'); base.paste((0, 0, 0, 0), (0, 0, 660, 172))   # the clouds need no strings here
save('book', base)
b = np.asarray(base).astype(int)
x0, y0, x1, y1 = 592, 618, 1492, 908
cw, ch = 560, 180
sheet = Image.new('RGBA', (cw * 8, ch * 4))
for i in range(32):
    im = np.asarray(load(LAY / f'race{i:02d}.png')).copy()
    d = (np.abs(im.astype(int) - b).max(2) > 10)
    m = d.copy()
    for s in (1, 2):
        for ax in (0, 1): m |= np.roll(d, s, ax) | np.roll(d, -s, ax)
    im[~m] = 0
    sheet.paste(Image.fromarray(im).crop((x0, y0, x1, y1)).resize((cw, ch), Image.LANCZOS), (i % 8 * cw, i // 8 * ch))
save('race', sheet, 56, False); META['race'] = [x0 / 2, y0 / 2, (x1 - x0) / 2, (y1 - y0) / 2]

poses()
for n in ('k-side', 'k-back'): im = load(LAY / f'{n}.png'); save(n, im.resize((im.width * 5 // 8, im.height * 5 // 8), Image.LANCZOS), scale=1.25)

# The four videos.
K = FILM / 'public/districts/klip'
for n, w in {'sweet': 640, 'wrong': 640, 'blue2': 680, 'orange2': 720}.items():
    im = fit(load(K / f'{n}.webp'), w); save(n, im.crop((0, 0, w, min(im.height, 760))), 68, False)
boss = fit(load(K / 'boss.webp'), 1500); save('boss', boss.crop((0, 0, 1500, 700)), 66, False)
fr = load(FRAME); fr = fit(fr, 1692); save('sabah', fr.crop((0, 60, 1692, 60 + 520)), 80, False)

save('hare', load(LAY / 'e-hare.png')); save('strip', load(LAY / 'e-strip.png')); save('wheel', load(LAY / 'e-wheel.png'))
save('ravens', load(LAY / 'f2.png')); save('terrace', load(LAY / 'f-roofs.png'))
for i in range(3): save(f'seal{i}', load(LAY / f'seal{i}.png'))

# The desk.
F = FILM / 'public/art/finale'
for n in ('room', 'desk', 'items', 'body-away', 'chair'):
    save('end-' + n, fit(load(F / f'{n}.webp'), 1692), 82)
strips()
