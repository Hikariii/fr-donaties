"""Stitch the screenshot parts made by tall.js into one picture per page and width,
then cut each picture into a contact sheet (v-<slug>-<width>.jpg) that is easy to read.

    python3 -I montage.py [WORK_DIR]      (default: $FR_WORK_DIR or ~/.cache/forerunner-website)

Needs Pillow.
"""
import glob
import os
import re
import sys

from PIL import Image

work = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('FR_WORK_DIR', os.path.expanduser('~/.cache/forerunner-website'))
os.chdir(work)

# 1. parts/<slug>-<w>-<nn>-<scrollY>-<height>.png -> look-<slug>-<w>.png
groups = {}
for f in sorted(glob.glob('parts/*.png')):
    m = re.match(r'parts/(.+)-(\d+)-(\d\d)-(\d+)-(\d+)\.png', f)
    if not m:
        continue
    slug, w, _, y, h = m.groups()
    groups.setdefault((slug, int(w), int(h)), []).append((int(y), f))
made = []
for (slug, w, h), parts in groups.items():
    canvas = Image.new('RGB', (w, h), 'white')
    for y, f in parts:
        canvas.paste(Image.open(f).convert('RGB'), (0, y))
    canvas.save(f'look-{slug}-{w}.png')
    made.append((slug, w))
    for _, f in parts:
        os.remove(f)

# 2. look-<slug>-<w>.png -> v-<slug>-<w>.jpg: columns of the page side by side
layout = {1280: (1900, .55), 768: (2200, .5), 390: (2300, .6)}
for slug, w in made:
    ch, sc = layout.get(w, (2000, .5))
    im = Image.open(f'look-{slug}-{w}.png').convert('RGB')
    rest = im.height - (560 if w >= 768 else 1000)  # the footer is left out
    n = max(1, -(-rest // ch))
    sheet = Image.new('RGB', (int((w * sc + 12) * n), int(ch * sc)), 'magenta')
    for i in range(n):
        tile = im.crop((0, i * ch, w, min((i + 1) * ch, im.height)))
        tile = tile.resize((int(w * sc), int(tile.height * sc)))
        sheet.paste(tile, (int(i * (w * sc + 12)), 0))
    sheet.save(f'v-{slug}-{w}.jpg', quality=85)
    print(os.path.join(work, f'v-{slug}-{w}.jpg'))
