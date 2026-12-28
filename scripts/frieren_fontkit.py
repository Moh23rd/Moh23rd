#!/usr/bin/env python3
"""Shared font helper for the Frieren profile SVG generators.

Downloads the open-source fonts (SIL Open Font License) from the Google Fonts
GitHub repository, instantiates the weight, and makes a tiny WOFF2 subset that
holds only the glyphs a generator needs. Fonts and subsets are cached in the
system temp folder, so a rebuild in CI makes the same bytes every time.
"""
import base64
import hashlib
import io
import tempfile
import urllib.request
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SOURCES = {
    'cinzel': 'https://github.com/google/fonts/raw/main/ofl/cinzel/Cinzel%5Bwght%5D.ttf',
    'ebgaramond': 'https://github.com/google/fonts/raw/main/ofl/ebgaramond/EBGaramond%5Bwght%5D.ttf',
    'ebgaramond-italic': 'https://github.com/google/fonts/raw/main/ofl/ebgaramond/EBGaramond-Italic%5Bwght%5D.ttf',
}
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
}
CACHE = Path(tempfile.gettempdir()) / 'moh-frieren-fonts'


def _source_path(key):
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f'{key}.ttf'
    if not path.exists():
        req = urllib.request.Request(SOURCES[key], headers=HEADERS)
        path.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return path


def _instance_path(key, weight):
    base = _source_path(key)
    out = CACHE / f'{key}-{weight}.ttf'
    if not out.exists():
        font = TTFont(base)
        if 'fvar' in font:
            font = instantiateVariableFont(font, {'wght': weight})
        font.save(out)
        font.close()
    return out


def load_font(family, weight, text, *, italic=False, kern=False):
    """Return metrics and a base64 WOFF2 subset for the glyphs in `text`."""
    if family == 'ebgaramond' and italic:
        key = 'ebgaramond-italic'
        css_family = 'EB Garamond'
    elif family == 'ebgaramond':
        key = 'ebgaramond'
        css_family = 'EB Garamond'
    else:
        key = family
        css_family = 'Cinzel'
    src = _instance_path(key, weight)
    chars = ''.join(sorted(set(text)))
    digest = hashlib.sha1(
        f'{key}|{weight}|{kern}|{chars}'.encode('utf-8')).hexdigest()[:12]
    subset_path = CACHE / f'{key}-{weight}-{digest}.woff2'
    if not subset_path.exists():
        font = TTFont(src)
        options = Options()
        options.flavor = 'woff2'
        options.no_hinting = True
        options.layout_features = ['kern'] if kern else []
        sub = Subsetter(options)
        sub.populate(text=chars if chars else ' ')
        sub.subset(font)
        font.flavor = 'woff2'
        font.save(subset_path)
        font.close()
    font = TTFont(src)
    upm = font['head'].unitsPerEm
    cmap = font.getBestCmap()
    hmtx = font['hmtx'].metrics
    advances = {}
    for ch in set(text) | {' '}:
        glyph = cmap.get(ord(ch))
        advances[ch] = hmtx[glyph][0] if glyph else upm * 0.5
    cap = getattr(font['OS/2'], 'sCapHeight', 0) or _bbox_height(font, 'H')
    xh = getattr(font['OS/2'], 'sxHeight', 0) or _bbox_height(font, 'x')
    asc = getattr(font['OS/2'], 'sTypoAscender', 0) or font['hhea'].ascent
    desc = -(getattr(font['OS/2'], 'sTypoDescender', 0) or font['hhea'].descent)
    glyph_h = {ch: _bbox_y(font, cmap.get(ord(ch))) for ch in set(text) | {' '}}
    font.close()
    return {
        'family': css_family,
        'weight': weight,
        'italic': italic,
        'b64': base64.b64encode(subset_path.read_bytes()).decode('ascii'),
        'advance': advances,
        'glyph_y': glyph_h,
        'upm': upm,
        'cap': cap / upm,
        'xh': xh / upm,
        'asc': asc / upm,
        'desc': desc / upm,
    }


def _bbox_y(font, glyph_name):
    if not glyph_name or 'glyf' not in font:
        return (0, 0)
    from fontTools.pens.boundsPen import BoundsPen
    glyph_set = font.getGlyphSet()
    pen = BoundsPen(glyph_set)
    glyph_set[glyph_name].draw(pen)
    return pen.bounds[1] / font['head'].unitsPerEm if pen.bounds else 0, \
        pen.bounds[3] / font['head'].unitsPerEm if pen.bounds else 0


def _bbox_height(font, ch):
    from fontTools.pens.boundsPen import BoundsPen
    name = font.getBestCmap().get(ord(ch))
    if not name:
        return font['head'].unitsPerEm * 0.7
    pen = BoundsPen(font.getGlyphSet())
    font.getGlyphSet()[name].draw(pen)
    return (pen.bounds[3] - pen.bounds[1]) if pen.bounds else font['head'].unitsPerEm * 0.7


def font_face_css(font, name=None):
    family = name or font['family']
    style = 'italic' if font['italic'] else 'normal'
    return (
        "@font-face {\n"
        f"      font-family: '{family}';\n"
        f"      font-style: {style};\n"
        f"      font-weight: {font['weight']};\n"
        "      src: url(data:font/woff2;base64," + font['b64'] + ") format('woff2');\n"
        "    }"
    )


def text_width(text, fs, font, *, tracking=0.0):
    """Advance-based width in px. `tracking` is extra px between letters."""
    upm = font['upm']
    adv = font['advance']
    width = sum(adv.get(ch, upm * 0.5) for ch in text) / upm * fs
    if len(text) > 1:
        width += tracking * (len(text) - 1)
    return width
