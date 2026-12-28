#!/usr/bin/env python3
"""Builds the blue moonweed blossom images for the Frieren footer.

The blossoms are real artwork from Frieren: Beyond Journey's End, not drawn
vectors. They are cropped from the official "Frieren & Himmel - Blue Moon Weed"
character special visual posted by the official anime account on X
(@Anime_Frieren, 8 December 2023):

  https://x.com/Anime_Frieren/status/1733144996533215249

The big face-on blossom in the lower-left corner of that visual is cut out with
a hand-traced mask, lightened and brightened a little, and saved as a small
transparent WebP for the dark and light footer themes. The flower is not
redrawn: only the colours are graded to sit well on GitHub's dark and light
backgrounds.

Usage:
  python3 scripts/make-frieren-flowers.py

Optional environment:
  FRIEREN_SRC_DIR  folder to cache the downloaded source visual
"""
import os
import tempfile
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren' / 'flowers'

SOURCE_URL = 'https://pbs.twimg.com/media/GA1eKPibcAA_Gnu.jpg?name=orig'
SOURCE_NAME = 'sougetsu_sp.jpg'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
}

# Crop box and hand-traced outline of the big face-on blue moonweed blossom in
# the lower-left corner of the official visual (2142 x 1525 pixels).
BOX = (440, 1380, 765, 1525)
OUTLINE = [
    (457, 1525), (455, 1496), (457, 1466), (461, 1442), (470, 1422),
    (487, 1406), (504, 1397), (519, 1396), (533, 1401), (546, 1411),
    (559, 1406), (573, 1408), (588, 1418), (600, 1434), (608, 1442),
    (602, 1445), (620, 1438), (632, 1438), (646, 1445), (659, 1457),
    (671, 1470), (681, 1484), (691, 1492), (709, 1498), (727, 1507),
    (743, 1515), (751, 1520), (744, 1525),
]
SUPERSAMPLE = 4

GRADES = {
    'dark': {'color': 1.85, 'brightness': 1.03, 'contrast': 1.08},
    'light': {'color': 1.65, 'brightness': 0.90, 'contrast': 1.10},
}


def source_dir():
    folder = Path(os.environ.get('FRIEREN_SRC_DIR')
                  or Path(tempfile.gettempdir()) / 'moh-frieren-source')
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def fetch_source(folder):
    path = folder / SOURCE_NAME
    if path.exists() and path.stat().st_size > 100_000:
        return path
    req = urllib.request.Request(SOURCE_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=180) as response:
        data = response.read()
    path.write_bytes(data)
    print(f'downloaded {SOURCE_NAME}: {len(data)} bytes')
    return path


def build_mask(size):
    """Soft anti-aliased mask from the traced outline."""
    w, h = size
    big = Image.new('L', (w * SUPERSAMPLE, h * SUPERSAMPLE), 0)
    points = [((x - BOX[0]) * SUPERSAMPLE, (y - BOX[1]) * SUPERSAMPLE)
              for x, y in OUTLINE]
    ImageDraw.Draw(big).polygon(points, fill=255)
    mask = big.resize(size, Image.LANCZOS)
    # Pull the edge in by a pixel to drop the pale background fringe.
    mask = mask.filter(ImageFilter.MinFilter(3))
    mask = mask.filter(ImageFilter.GaussianBlur(0.5))
    # Tighten the soft edge so the petals stay crisp on dark backgrounds.
    mask = mask.point(lambda v: int(max(0, min(255, (v / 255 - 0.10) / 0.82 * 255))))
    return mask


def defringe(crop, mask):
    """Tint the semi-transparent rim pixels slightly blue to hide light halos."""
    r, g, b = crop.split()
    tinted = Image.merge('RGB', (
        r.point(lambda v: min(255, int(v * 0.92))),
        g.point(lambda v: min(255, int(v * 0.94))),
        b,
    ))
    rim = mask.point(lambda v: 255 if 8 < v < 248 else 0)
    return Image.composite(tinted, crop, rim)


def grade(img, mask, theme):
    settings = GRADES[theme]
    out = ImageEnhance.Color(img).enhance(settings['color'])
    out = ImageEnhance.Brightness(out).enhance(settings['brightness'])
    out = ImageEnhance.Contrast(out).enhance(settings['contrast'])
    out = out.convert('RGBA')
    out.putalpha(mask)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    source = fetch_source(source_dir())
    with Image.open(source) as full:
        if full.size != (2142, 1525):
            raise RuntimeError(f'Unexpected official visual size: {full.size}')
        crop = full.convert('RGB').crop(BOX)
    mask = build_mask(crop.size)
    crop = defringe(crop, mask)
    for theme in ('dark', 'light'):
        blossom = grade(crop, mask, theme)
        path = OUT / f'moonweed-{theme}.webp'
        blossom.save(path, 'WEBP', quality=92, method=6)
        print(f'{path.name}: {blossom.size[0]}x{blossom.size[1]}, '
              f'{path.stat().st_size} bytes')


if __name__ == '__main__':
    main()
