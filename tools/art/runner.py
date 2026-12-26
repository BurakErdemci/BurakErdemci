"""The twelve poses he crosses the roofs with, as one strip: python runner.py <opening film>. Needs Pillow.

He is small and the city behind him is all lit windows, so he is a sticker: a thick bone rim, then ink."""
from pathlib import Path
import json, sys
from PIL import Image, ImageFilter

SRC = Path(sys.argv[1]) / 'public/art/runner'
j = json.loads((SRC / 'runner.json').read_text())
sheets = {k: Image.open(SRC / v['src']).convert('RGBA') for k, v in j['sheets'].items()}
POSES = [f'run-side-{i}' for i in range(8)] + ['leap-takeoff', 'leap-stretch', 'leap-fall', 'leap-land']
K, CELL, OX, OY = 160 / 512, 210, 92, 188


def rim(im, r, colour):
    a = im.getchannel('A').point(lambda v: 255 if v > 90 else 0)
    for _ in range(r // 2):
        a = a.filter(ImageFilter.MaxFilter(5))
    a = a.filter(ImageFilter.GaussianBlur(1)).point(lambda v: min(255, max(0, (v - 90) * 4)))
    out = Image.new('RGBA', im.size, colour); out.putalpha(a); out.alpha_composite(im)
    return out


def poses(tall_of, save):
    """The larger single poses of the way down, with the same rim. `save(name, picture, pivot)` files them."""
    for n, (tall, rimmed) in tall_of.items():
        x, y, w, h, px, py = j['frames'][n]; k = tall * 2 / 512
        im = sheets[j['sheetOf'][n]].crop((x, y, x + w, y + h)); im = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
        if rimmed:
            pad = 10; big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad)); big.alpha_composite(im, (pad, pad))
            im = rim(rim(big, 4, '#F4F1EA'), 4, '#0A0A0A'); px, py = px + pad / k, py + pad / k
        save(n, im, (px * k / 2, py * k / 2))


def crossing():
    strip = Image.new('RGBA', (CELL * len(POSES), CELL))
    for i, n in enumerate(POSES):
        x, y, w, h, px, py = j['frames'][n]
        im = sheets[j['sheetOf'][n]].crop((x, y, x + w, y + h)).resize((round(w * K), round(h * K)), Image.LANCZOS)
        cell = Image.new('RGBA', (CELL, CELL)); cell.alpha_composite(im, (max(0, round(OX - px * K)), max(0, round(OY - py * K))))
        strip.paste(rim(rim(cell, 4, '#F4F1EA'), 4, '#0A0A0A'), (i * CELL, 0))
    strip.save(Path(__file__).resolve().parents[1] / 'kit/run.webp', quality=80, method=6)

if __name__ == '__main__':
    crossing()
