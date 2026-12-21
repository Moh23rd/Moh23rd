#!/usr/bin/env python3
"""Builds the horror MOH23RD footer with dying Gerbera-style daisies.

Inspired by the white and red daisies from Chainsaw Man - The Movie: Reze Arc:
a white daisy for Denji on the left corners and a red daisy for Reze on the
right corners. The petals are torn, drooping and falling. The wordmark uses
Orbitron 900, the same font as the README headings, with a red shadow, two
scratch cuts and slow blood drips. Three widths (wide, mid, narrow) and two
themes (dark, light). All flowers sway and lose petals very slowly.
"""
import base64
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'

WORD = 'MOH23RD'
INK_LEFT_RATIO = 0.054
INK_RIGHT_RATIO = 0.056

# W, H: canvas. fs: wordmark size. R: daisy radius.
VARIANTS = {
    '': {'W': 680, 'H': 226, 'fs': 92.0, 'R': 48.0, 'corners': 'quad'},
    'mid': {'W': 560, 'H': 188, 'fs': 72.0, 'R': 40.0, 'corners': 'quad'},
    'narrow': {'W': 340, 'H': 126, 'fs': 45.0, 'R': 28.0, 'corners': 'diag'},
}

def load_font():
    """Download Orbitron 900 (latin) and subset it to the wordmark glyphs."""
    import re
    import sys
    import tempfile
    import urllib.request
    from fontTools.subset import main as subset_main
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    tmp = Path(tempfile.gettempdir())
    out = tmp / 'moh-orbitron-footer.woff2'
    if not out.exists():
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
        }
        css_url = 'https://fonts.googleapis.com/css2?family=Orbitron:wght@900&display=swap'
        req = urllib.request.Request(css_url, headers=headers)
        css = urllib.request.urlopen(req, timeout=30).read().decode()
        block = re.search(r'/\\* latin \\*/\\s*@font-face\\s*\\{([^}]+)\\}', css).group(1)
        font_url = re.search(r'url\\((https://[^)]+)\\)', block).group(1)
        full = tmp / 'moh-orbitron-full.woff2'
        full.write_bytes(urllib.request.urlopen(urllib.request.Request(font_url, headers=headers), timeout=30).read())
        font = TTFont(full)
        if 'fvar' in font:
            font = instantiateVariableFont(font, {'wght': 900})
        src = tmp / 'moh-orbitron-900-full.ttf'
        font.save(src)
        font.close()
        chars = tmp / 'moh-orbitron-chars.txt'
        chars.write_text(WORD)
        old = sys.argv[:]
        sys.argv = [
            'pyftsubset', str(src), f'--text-file={chars}', '--flavor=woff2',
            f'--output-file={out}', '--layout-features=', '--no-hinting', '--desubroutinize',
        ]
        subset_main()
        sys.argv = old
    font = TTFont(out)
    upm = font['head'].unitsPerEm
    hmtx = font['hmtx'].metrics
    cmap = font.getBestCmap()
    advance = {ch: hmtx[cmap[ord(ch)]][0] for ch in WORD}
    cap_height = getattr(font['OS/2'], 'sCapHeight', None)
    cap_ratio = cap_height / upm if cap_height else 0.72
    b64 = base64.b64encode(out.read_bytes()).decode('ascii')
    font.close()
    return b64, advance, cap_ratio


FONT_B64, ADVANCE, CAP_RATIO = load_font()
WORD_UNITS = sum(ADVANCE[c] for c in WORD)


# ---------------------------------------------------------------------------
# Petal shapes
# ---------------------------------------------------------------------------

def petal_path(base_r, length, w, bend, tip):
    """A long daisy petal pointing up. Base sits at y=-base_r."""
    y0 = -base_r
    y1 = -(base_r + length)
    l = length
    s = f'M{-w * 0.35:.2f},{y0:.2f} '
    s += (
        f'C{-w * 1.28:.2f},{y0 - l * 0.24:.2f} '
        f'{-w * 1.12 + bend * 0.35:.2f},{y1 + l * 0.24:.2f} '
        f'{bend - w:.2f},{y1 + l * 0.05:.2f} '
    )
    if tip == 'round':
        s += (
            f'C{bend - w * 0.58:.2f},{y1 - w * 0.30:.2f} '
            f'{bend + w * 0.58:.2f},{y1 - w * 0.30:.2f} '
            f'{bend + w:.2f},{y1 + l * 0.05:.2f} '
        )
    elif tip == 'point':
        s += (
            f'C{bend - w * 0.45:.2f},{y1 - w * 0.10:.2f} '
            f'{bend - w * 0.12:.2f},{y1 - w * 0.45:.2f} '
            f'{bend:.2f},{y1 - w * 0.62:.2f} '
            f'C{bend + w * 0.16:.2f},{y1 - w * 0.40:.2f} '
            f'{bend + w * 0.46:.2f},{y1 - w * 0.08:.2f} '
            f'{bend + w:.2f},{y1 + l * 0.06:.2f} '
        )
    elif tip == 'split':
        s += (
            f'L{bend - w * 0.34:.2f},{y1 - w * 0.12:.2f} '
            f'C{bend - w * 0.20:.2f},{y1 - w * 0.32:.2f} '
            f'{bend - w * 0.06:.2f},{y1 - w * 0.32:.2f} '
            f'{bend - w * 0.02:.2f},{y1 - w * 0.06:.2f} '
            f'L{bend + w * 0.04:.2f},{y1 + l * 0.18:.2f} '
            f'L{bend + w * 0.36:.2f},{y1 - w * 0.20:.2f} '
            f'C{bend + w * 0.52:.2f},{y1 - w * 0.34:.2f} '
            f'{bend + w * 0.72:.2f},{y1 - w * 0.22:.2f} '
            f'{bend + w:.2f},{y1 + l * 0.05:.2f} '
        )
    else:  # torn: jagged, bitten-off tip
        s += (
            f'L{bend - w * 0.72:.2f},{y1 + l * 0.10:.2f} '
            f'L{bend - w * 0.25:.2f},{y1 - w * 0.10:.2f} '
            f'L{bend + w * 0.10:.2f},{y1 + l * 0.15:.2f} '
            f'L{bend + w * 0.46:.2f},{y1 - w * 0.08:.2f} '
            f'L{bend + w * 0.88:.2f},{y1 + l * 0.09:.2f} '
        )
    s += (
        f'C{w * 1.12 + bend * 0.35:.2f},{y1 + l * 0.24:.2f} '
        f'{w * 1.28:.2f},{y0 - l * 0.24:.2f} '
        f'{w * 0.35:.2f},{y0:.2f} Z'
    )
    return s


def vein_path(base_r, length, bend):
    y0 = -base_r
    y1 = -(base_r + length)
    l = length
    return (
        f'M{bend * 0.06:.2f},{y0 - l * 0.14:.2f} '
        f'Q{bend * 0.42:.2f},{y0 - l * 0.56:.2f} '
        f'{bend * 0.86:.2f},{y1 + l * 0.16:.2f}'
    )


def loose_petal_path(length, w, bend, tip):
    """Small detached petal with its base at 0,0 and tip at 0,-length."""
    return petal_path(0.0, length, w, bend, tip)


def drip_path(x, y, length, w, bulb):
    """A hanging blood drip starting at (x, y) and going down."""
    top = y
    end = y + length
    return (
        f'M{x - w:.2f},{top:.2f} '
        f'L{x + w:.2f},{top:.2f} '
        f'C{x + w:.2f},{top + length * 0.42:.2f} {x + bulb:.2f},{top + length * 0.48:.2f} {x + bulb:.2f},{end - bulb:.2f} '
        f'C{x + bulb:.2f},{end + bulb * 0.85:.2f} {x - bulb:.2f},{end + bulb * 0.85:.2f} {x - bulb:.2f},{end - bulb:.2f} '
        f'C{x - bulb:.2f},{top + length * 0.48:.2f} {x - w:.2f},{top + length * 0.42:.2f} {x - w:.2f},{top:.2f} Z'
    )


def slash_polygon(x1, y1, x2, y2, width, seed):
    """A jagged scratch cut from (x1,y1) to (x2,y2)."""
    rng = random.Random(seed)
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    nx, ny = -dy / length, dx / length
    steps = 5
    left, right = [], []
    for i in range(steps + 1):
        t = i / steps
        cx = x1 + dx * t + nx * rng.uniform(-width * 0.25, width * 0.25)
        cy = y1 + dy * t + ny * rng.uniform(-width * 0.25, width * 0.25)
        half = width * (0.28 if i in (0, steps) else 1.0) * rng.uniform(0.75, 1.15)
        left.append((cx - nx * half, cy - ny * half))
        right.append((cx + nx * half, cy + ny * half))
    pts = left + right[::-1]
    return 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts) + ' Z'


# ---------------------------------------------------------------------------
# Flower markup
# ---------------------------------------------------------------------------

def palette(kind, theme):
    if kind == 'white':
        if theme == 'dark':
            return {
                'petals': ['#F5EFE7', '#E8DDD2', '#FCF8F2', '#D8CABD'],
                'edge': '#2A070B',
                'inner': ['#BFAEA1', '#CDBEB1', '#A9988C'],
                'vein': '#7A665E',
                'vein_op': '0.55',
                'rot': '#6B4F47',
                'center': '#160809',
                'ring': '#8C6B2F',
                'core': '#1C0B0C',
                'seeds': ['#C9A14A', '#E9DFD3', '#7A0A12'],
                'blood': '#C91622',
                'blood_edge': '#3A070C',
            }
        return {
            'petals': ['#FDF8F2', '#EFE4D8', '#FFFFFF', '#DECFC0'],
            'edge': '#2A070B',
            'inner': ['#C4B3A5', '#D2C2B4', '#AE9C8E'],
            'vein': '#7A665E',
            'vein_op': '0.60',
            'rot': '#6B4F47',
            'center': '#160809',
            'ring': '#8C6B2F',
            'core': '#1C0B0C',
            'seeds': ['#B89038', '#F4ECE4', '#7A0A12'],
            'blood': '#B3121D',
            'blood_edge': '#3A070C',
        }
    # red daisy (Reze)
    if theme == 'dark':
        fills = ['#C91421', '#B3101C', '#DE1D2C', '#9E0C17']
        inner = ['#8A0B14', '#A00F1B', '#73080F']
    else:
        fills = ['#C0121E', '#A90E19', '#D61A28', '#960B14']
        inner = ['#840A13', '#9A0D18', '#6E070E']
    return {
        'petals': fills,
        'edge': '#280508',
        'inner': inner,
        'vein': '#4A050B',
        'vein_op': '0.70',
        'rot': '#4A050B',
        'center': '#150608',
        'ring': '#8C6B2F',
        'core': '#1A0809',
        'seeds': ['#C9A14A', '#E9DFD3', '#3A070C'],
        'blood': '#D91622' if theme == 'dark' else '#A90E19',
        'blood_edge': '#2A0508',
    }


def flower_markup(kind, cx, cy, R, theme, *, seed, petals=15, missing=2, droop=0.4,
                  sway_dur=13.5, sway_begin=0.0, fall=None):
    pal = palette(kind, theme)
    rng = random.Random(seed)
    base_rot = rng.uniform(0, 360)
    skip = set(rng.sample(range(petals), min(missing, petals - 5)))
    sw = max(0.75, R * 0.034)
    base_r = R * 0.23

    outer = []
    for i in range(petals):
        if i in skip:
            continue
        pr = random.Random(seed * 7919 + i * 131 + 7)
        angle = base_rot + i * 360.0 / petals + pr.uniform(-5.0, 5.0)
        wilt = pr.random() < (0.25 + 0.65 * droop)
        radius = R * pr.uniform(0.82, 1.00) * (1 - droop * (0.30 if wilt else 0.06) * pr.uniform(0.35, 1.0))
        length = max(R * 0.34, radius - base_r)
        bend = 0.0
        if wilt or droop > 0.3:
            bend = pr.choice((-1, 1)) * R * droop * (pr.uniform(0.18, 0.62) if wilt else pr.uniform(0.0, 0.10))
        w = R * pr.uniform(0.095, 0.140) * (0.80 if wilt and droop > 0.5 else 1.0)
        tip = pr.choices(('round', 'torn', 'split', 'point'), weights=(34, 32, 22, 12))[0]
        fill = pr.choice(pal['petals'])
        d = petal_path(base_r, length, w, bend, tip)
        vein = vein_path(base_r, length, bend)
        piece = (
            f'<g transform="rotate({angle:.1f})">'
            f'<path d="{d}" fill="{fill}" stroke="{pal["edge"]}" stroke-width="{sw:.2f}" stroke-linejoin="round" />'
        )
        if pr.random() < 0.32 + droop * 0.35:
            rx = w * pr.uniform(0.35, 0.55)
            ry = max(1.2, length * pr.uniform(0.10, 0.16))
            px = bend * pr.uniform(0.45, 0.8)
            py = -base_r - length * pr.uniform(0.62, 0.86)
            piece += f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{pal["rot"]}" opacity="0.55" />'
        piece += (
            f'<path d="{vein}" fill="none" stroke="{pal["vein"]}" stroke-width="{sw * 0.55:.2f}" '
            f'stroke-linecap="round" opacity="{pal["vein_op"]}" />'
            f'</g>'
        )
        outer.append(piece)

    inner = []
    inner_n = max(5, int(round(petals * 0.58)))
    inner_rot = base_rot + 180.0 / petals
    for j in range(inner_n):
        if rng.random() < 0.18 + droop * 0.25:
            continue
        pr = random.Random(seed * 6151 + j * 53 + 3)
        angle = inner_rot + j * 360.0 / inner_n + pr.uniform(-8.0, 8.0)
        radius = R * pr.uniform(0.52, 0.68) * (1 - droop * 0.16)
        length = max(R * 0.22, radius - base_r * 0.8)
        bend = pr.choice((-1, 1)) * R * droop * pr.uniform(0.0, 0.3)
        w = R * pr.uniform(0.082, 0.115)
        tip = pr.choice(('torn', 'split', 'point', 'round'))
        fill = pr.choice(pal['inner'])
        d = petal_path(base_r * 0.8, length, w, bend, tip)
        inner.append(
            f'<g transform="rotate({angle:.1f})">'
            f'<path d="{d}" fill="{fill}" stroke="{pal["edge"]}" stroke-width="{sw * 0.85:.2f}" stroke-linejoin="round" />'
            f'<path d="{vein_path(base_r * 0.8, length, bend)}" fill="none" stroke="{pal["vein"]}" '
            f'stroke-width="{sw * 0.45:.2f}" stroke-linecap="round" opacity="0.6" />'
            f'</g>'
        )

    # Dead, irregular seed head.
    crng = random.Random(seed * 97 + 11)
    pts = []
    for k in range(20):
        a = 2 * math.pi * k / 20
        rr = R * (0.295 + crng.uniform(-0.035, 0.04))
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    center_d = 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts) + ' Z'
    center = (
        f'<path d="{center_d}" fill="{pal["center"]}" stroke="{pal["edge"]}" stroke-width="{sw:.2f}" stroke-linejoin="round" />'
        f'<circle r="{R * 0.215:.2f}" fill="{pal["ring"]}" opacity="0.88" />'
        f'<circle r="{R * 0.155:.2f}" fill="{pal["core"]}" />'
    )
    seeds = []
    for k in range(10):
        a = 2 * math.pi * k / 10 + crng.uniform(-0.25, 0.25)
        rr = R * crng.uniform(0.17, 0.205)
        sr = R * crng.uniform(0.020, 0.034)
        seeds.append(
            f'<circle cx="{math.cos(a) * rr:.2f}" cy="{math.sin(a) * rr:.2f}" r="{sr:.2f}" '
            f'fill="{crng.choice(pal["seeds"])}" />'
        )
    for k in range(3):
        a = crng.uniform(0, 2 * math.pi)
        rr = R * crng.uniform(0.03, 0.10)
        seeds.append(
            f'<circle cx="{math.cos(a) * rr:.2f}" cy="{math.sin(a) * rr:.2f}" r="{R * 0.028:.2f}" '
            f'fill="{pal["seeds"][1]}" opacity="0.85" />'
        )

    # One or two blood drips hanging from the dying flower head.
    flower_drips = []
    for k in range(2 if droop >= 0.45 else 1):
        dr = random.Random(seed * 43 + k * 17 + 5)
        dx = R * dr.uniform(-0.35, 0.38)
        dy = R * dr.uniform(0.42, 0.66)
        dl = R * dr.uniform(0.26, 0.50)
        bw = max(0.9, R * 0.030)
        bulb = max(1.7, R * 0.075)
        flower_drips.append(
            f'<path d="{drip_path(dx, dy, dl, bw, bulb)}" fill="{pal["blood"]}" '
            f'stroke="{pal["blood_edge"]}" stroke-width="0.9" />'
        )

    body = (
        f'<g>\n'
        f'  <animateTransform attributeName="transform" type="rotate" '
        f'values="-1.9;1.6;-1.9" keyTimes="0;0.5;1" dur="{sway_dur:g}s" '
        f'begin="{sway_begin:g}s" repeatCount="indefinite" calcMode="spline" '
        f'keySplines="0.42 0 0.58 1;0.42 0 0.58 1" />\n'
        f'  {"".join(outer)}\n'
        f'  {"".join(inner)}\n'
        f'  {center}\n'
        f'  {"".join(seeds)}\n'
        f'  {"".join(flower_drips)}\n'
        f'</g>'
    )

    falling = ''
    if fall:
        fdx, fdy, fbegin, fdur, fsize = fall
        frng = random.Random(seed * 31 + 19)
        fl = R * fsize
        fw = R * frng.uniform(0.075, 0.10)
        fb = frng.choice((-1, 1)) * R * 0.05
        ftip = frng.choice(('torn', 'round', 'split'))
        ffill = frng.choice(pal['petals'])
        fpath = loose_petal_path(fl, fw, fb, ftip)
        fvein = vein_path(0.0, fl, fb)
        fang = frng.uniform(0, 360)
        sx = frng.uniform(-0.15, 0.15) * R
        sy = R * 0.35
        falling = f'''
  <g transform="translate({sx:.2f} {sy:.2f})">
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0;{fdx * 0.55:.2f} {fdy * 0.48:.2f};{fdx:.2f} {fdy:.2f}" keyTimes="0;0.5;1" dur="{fdur:g}s" begin="{fbegin:g}s" repeatCount="indefinite" calcMode="spline" keySplines="0.35 0 0.65 1;0.35 0 0.65 1" />
      <g opacity="0">
        <animate attributeName="opacity" values="0;0.92;0.92;0" keyTimes="0;0.10;0.76;0.93" dur="{fdur:g}s" begin="{fbegin:g}s" repeatCount="indefinite" />
        <g>
          <animateTransform attributeName="transform" type="rotate" values="{fang:.1f};{fang + 55:.1f};{fang + 115:.1f}" keyTimes="0;0.55;1" dur="{fdur:g}s" begin="{fbegin:g}s" repeatCount="indefinite" calcMode="spline" keySplines="0.35 0 0.65 1;0.35 0 0.65 1" />
          <g transform="translate(0 {fl * 0.5:.2f})">
            <path d="{fpath}" fill="{ffill}" stroke="{pal['edge']}" stroke-width="{max(0.65, sw * 0.8):.2f}" stroke-linejoin="round" />
            <path d="{fvein}" fill="none" stroke="{pal['vein']}" stroke-width="{max(0.4, sw * 0.45):.2f}" stroke-linecap="round" opacity="{pal['vein_op']}" />
          </g>
        </g>
      </g>
    </g>
  </g>'''
    else:
        falling = ''

    return (
        f'    <g transform="translate({cx:.2f} {cy:.2f})">\n'
        f'      {body}{falling}\n'
        f'    </g>'
    )


def static_petal_markup(kind, theme, x, y, size, angle, seed):
    pal = palette(kind, theme)
    r = random.Random(seed)
    w = size * 0.16
    bend = r.choice((-1, 1)) * size * 0.10
    tip = r.choice(('torn', 'round', 'split'))
    sw = max(0.65, size * 0.075)
    return (
        f'    <g transform="translate({x:.2f} {y:.2f}) rotate({angle:.1f})">'
        f'<g transform="translate(0 {size * 0.5:.2f})">'
        f'<path d="{loose_petal_path(size, w, bend, tip)}" fill="{r.choice(pal["petals"])}" '
        f'stroke="{pal["edge"]}" stroke-width="{sw:.2f}" stroke-linejoin="round" />'
        f'<path d="{vein_path(0.0, size, bend)}" fill="none" stroke="{pal["vein"]}" '
        f'stroke-width="{sw * 0.5:.2f}" stroke-linecap="round" opacity="{pal["vein_op"]}" />'
        f'</g></g>'
    )


# ---------------------------------------------------------------------------
# Full SVG
# ---------------------------------------------------------------------------

def build(V, theme):
    W, H, fs, R = V['W'], V['H'], V['fs'], V['R']
    adv_w = WORD_UNITS / 1000.0 * fs
    adv_left = (W - adv_w) / 2.0
    ink_left = adv_left + INK_LEFT_RATIO * fs
    ink_right = adv_left + adv_w - INK_RIGHT_RATIO * fs
    cap = CAP_RATIO * fs
    shadow_x = round(fs * 0.045, 2)
    shadow_y = round(fs * 0.060, 2)
    baseline = H / 2.0 + cap / 2.0 - shadow_y / 2.0
    ink_top = baseline - cap
    word_w = ink_right - ink_left

    if theme == 'dark':
        fill = '#F2E9E4'
        shade = '#C91622'
        drip_fill = '#D91622'
    else:
        fill = '#0D0D0D'
        shade = '#D21627'
        drip_fill = '#C0121E'
    drip_edge = '#3A070C'

    white_pal = palette('white', theme)
    red_pal = palette('red', theme)

    flowers = []
    loose = []
    if V['corners'] == 'quad':
        cx_left = ink_left - R * 0.32
        cx_right = ink_right + R * 0.32
        top_y = ink_top - R * 0.38
        bot_y = baseline + R * 0.38
        # White daisies (Denji) on the left: top frayed, bottom mostly wilted.
        flowers.append(flower_markup(
            'white', cx_left, top_y, R, theme, seed=101, petals=16, missing=1, droop=0.22,
            sway_dur=13.6, sway_begin=0.0, fall=(-R * 0.42, R * 1.05, -4.0, 16.0, 0.33),
        ))
        flowers.append(flower_markup(
            'white', cx_left, bot_y, R, theme, seed=102, petals=14, missing=6, droop=0.72,
            sway_dur=15.2, sway_begin=-5.3, fall=(-R * 0.28, R * 0.58, -11.0, 18.0, 0.28),
        ))
        # Red daisies (Reze) on the right: ragged, bottom more torn.
        flowers.append(flower_markup(
            'red', cx_right, top_y, R, theme, seed=103, petals=15, missing=2, droop=0.36,
            sway_dur=14.4, sway_begin=-7.1, fall=(R * 0.42, R * 1.00, -8.0, 17.0, 0.32),
        ))
        flowers.append(flower_markup(
            'red', cx_right, bot_y, R, theme, seed=104, petals=14, missing=5, droop=0.66,
            sway_dur=16.0, sway_begin=-2.6, fall=(R * 0.26, R * 0.55, -14.0, 19.0, 0.27),
        ))
        loose.append(static_petal_markup('white', theme, ink_left - R * 0.52, H - R * 0.20, R * 0.54, -64, 7))
        loose.append(static_petal_markup('red', theme, ink_right + R * 0.52, H - R * 0.18, R * 0.52, 62, 8))
    else:
        # Narrow: one white daisy top-left and one red daisy bottom-right.
        flowers.append(flower_markup(
            'white', ink_left - R * 0.25, ink_top - R * 0.20, R, theme, seed=201, petals=15, missing=4, droop=0.48,
            sway_dur=14.2, sway_begin=0.0, fall=(-R * 0.34, R * 0.95, -5.0, 17.0, 0.34),
        ))
        flowers.append(flower_markup(
            'red', ink_right + R * 0.25, baseline + R * 0.22, R, theme, seed=202, petals=14, missing=5, droop=0.66,
            sway_dur=15.8, sway_begin=-6.4, fall=(R * 0.26, R * 0.62, -12.0, 19.0, 0.29),
        ))

    # Scratch cuts through the main wordmark. The red shadow shows through.
    cuts = [
        slash_polygon(ink_left + word_w * 0.075, ink_top - fs * 0.10,
                      ink_left + word_w * 0.185, baseline + fs * 0.09, fs * 0.030, 31),
        slash_polygon(ink_left + word_w * 0.635, ink_top - fs * 0.08,
                      ink_left + word_w * 0.735, baseline + fs * 0.10, fs * 0.026, 32),
    ]
    mask = (
        f'    <mask id="cuts" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">\n'
        f'      <rect x="0" y="0" width="{W}" height="{H}" fill="white" />\n'
        f'      <path d="{cuts[0]}" fill="black" />\n'
        f'      <path d="{cuts[1]}" fill="black" />\n'
        f'    </mask>'
    )

    shadow = (
        f'    <text x="{W / 2.0 + shadow_x:.2f}" y="{baseline + shadow_y:.2f}" text-anchor="middle" '
        f'font-family="\'Orbitron\', sans-serif" font-weight="900" font-size="{fs:g}" fill="{shade}">{WORD}</text>'
    )
    word = (
        f'    <text x="{W / 2.0:.2f}" y="{baseline:.2f}" text-anchor="middle" '
        f'font-family="\'Orbitron\', sans-serif" font-weight="900" font-size="{fs:g}" fill="{fill}" '
        f'mask="url(#cuts)">{WORD}</text>'
    )

    # Slow blood drips hanging from the bottom of a few letters.
    char_x = {}
    x = adv_left
    for ch in WORD:
        char_x[ch] = x + ADVANCE[ch] / 1000.0 * fs / 2.0
        x += ADVANCE[ch] / 1000.0 * fs
    if V['corners'] == 'quad':
        drip_specs = [('O', 0.02, 0.15), ('2', 0.05, 0.11), ('D', 0.30, 0.13)]
    else:
        drip_specs = [('O', 0.16, 0.16), ('D', 0.34, 0.17)]
    drips = []
    for idx, (ch, frac, len_ratio) in enumerate(drip_specs):
        dx = char_x[ch] - adv_w / 2.0 + W / 2.0 - shadow_x * 0.5 + fs * (frac - 0.02) * (-1 if idx % 2 else 1)
        dy = baseline - fs * 0.025
        dl = fs * len_ratio
        r = random.Random(410 + idx)
        drips.append(
            f'    <path d="{drip_path(dx, dy, dl, max(1.1, fs * 0.016), max(2.2, fs * 0.036))}" '
            f'fill="{drip_fill}" stroke="{drip_edge}" stroke-width="0.9" />'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        'aria-label="Wilted MOH23RD wordmark with dying white daisies on the left corners and dying red daisies on the right corners">\n'
        '  <style>\n'
        '    @font-face {\n'
        '      font-family: \'Orbitron\';\n'
        '      font-style: normal;\n'
        '      font-weight: 900;\n'
        '      src: url(data:font/woff2;base64,' + FONT_B64 + ') format(\'woff2\');\n'
        '    }\n'
        '  </style>\n'
        '  <defs>\n' + mask + '\n  </defs>\n'
        '  <g>\n' + '\n'.join(flowers) + '\n  </g>\n'
        '  <g>\n' + '\n'.join(loose) + '\n  </g>\n'
        '  <g>\n' + shadow + '\n' + word + '\n' + '\n'.join(drips) + '\n  </g>\n'
        '</svg>\n'
    )


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for key, V in VARIANTS.items():
        suffix = f'-{key or "wide"}'
        dark = build(V, 'dark')
        light = build(V, 'light')
        (ASSETS / f'footer-dark{suffix}.svg').write_text(dark)
        (ASSETS / f'footer-light{suffix}.svg').write_text(light)
        print(f'footer{suffix}: {V["W"]}x{V["H"]}, {len(dark.encode())} bytes')


if __name__ == '__main__':
    main()
