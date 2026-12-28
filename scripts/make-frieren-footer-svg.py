#!/usr/bin/env python3
"""Builds the Frieren MOH23RD footer: a moonlit garden with blue moonweed.

Inspired by Frieren: Beyond Journey's End. Every colour is a flat, solid
colour: there are no gradients in this graphic. A gold Cinzel wordmark sits
over a slowly swaying, colourful magic circle (gold, azure, rose, mint and
violet rings and stars). Real blue moonweed blossoms from the official
"Frieren & Himmel - Blue Moon Weed" visual grow from the bottom corners on
simple green leaves (the blossom images are built by
scripts/make-frieren-flowers.py and embedded below). A gold crescent moon
and four-point stars in gold, azure, rose, mint, violet and amber twinkle
above, and small motes of light drift upward. Three widths (wide, mid, narrow)
and two themes (dark, light). Every animation is a smooth loop so the narrow
footer also converts cleanly to a 12 second GIF.
"""
import base64
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frieren_fontkit import load_font, font_face_css, text_width  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren'
FLOWERS = OUT / 'flowers'

WORD = 'MOH23RD'
WEIGHT = 700
FLOWER_ASPECT = 325.0 / 145.0

VARIANTS = {
    '': {
        'W': 680, 'H': 232, 'fs': 88.0, 'wc': 0.465,
        'circle': 1.62, 'ul': 0.29, 'ul_gap': 0.22, 'ul_star': 5.2,
        'moon': (596.0, 42.0, 11.5),
        'flower_w': 150.0, 'flower_x': (94.0, 586.0), 'sway': 1.35,
    },
    'mid': {
        'W': 560, 'H': 190, 'fs': 72.0, 'wc': 0.465,
        'circle': 1.62, 'ul': 0.29, 'ul_gap': 0.22, 'ul_star': 4.6,
        'moon': (488.0, 34.0, 9.2),
        'flower_w': 114.0, 'flower_x': (78.0, 482.0), 'sway': 1.25,
    },
    'narrow': {
        'W': 340, 'H': 130, 'fs': 44.0, 'wc': 0.46,
        'circle': 1.62, 'ul': 0.29, 'ul_gap': 0.22, 'ul_star': 3.5,
        'moon': (306.0, 24.0, 6.4), 'soft': True,
        'flower_w': 72.0, 'flower_x': (46.0, 294.0), 'sway': 0.8,
    },
}

# Stars in 680x232 design space: (x, y, r, kind, dur, begin, low, high)
STARS = [
    (34, 30, 2.4, 'gold', 4.6, -1.2, 0.35, 1.0),
    (88, 24, 1.4, 'azure', 5.4, -3.1, 0.30, 0.9),
    (104, 60, 1.8, 'rose', 4.1, -2.0, 0.30, 0.85),
    (152, 26, 1.5, 'mint', 5.0, -0.4, 0.30, 0.95),
    (212, 52, 2.1, 'violet', 4.4, -2.6, 0.35, 0.95),
    (286, 20, 1.3, 'amber', 5.6, -4.4, 0.25, 0.85),
    (330, 44, 1.2, 'mint', 4.6, -3.4, 0.25, 0.85),
    (366, 16, 1.6, 'azure', 5.0, -2.2, 0.30, 0.9),
    (446, 24, 1.5, 'rose', 4.9, -1.8, 0.30, 0.9),
    (486, 52, 2.0, 'gold', 4.3, -3.6, 0.30, 0.95),
    (536, 30, 2.6, 'azure', 5.2, -0.9, 0.35, 1.0),
    (648, 108, 2.2, 'mint', 4.7, -2.9, 0.30, 0.95),
    (28, 116, 1.9, 'violet', 5.1, -4.9, 0.30, 0.9),
    (42, 164, 1.4, 'amber', 4.5, -1.5, 0.25, 0.85),
    (662, 64, 1.4, 'rose', 5.5, -3.8, 0.25, 0.85),
    (620, 198, 1.6, 'gold', 4.8, -2.2, 0.30, 0.9),
]

# The narrow SVG becomes a 12 second GIF, so it carries fewer moving parts
# (a smaller set of stars and motes) to keep the GIF light.
SOFT_STARS = [
    (34, 30, 2.6, 'gold', 4.6, -1.2, 0.35, 1.0),
    (104, 56, 1.8, 'rose', 5.1, -2.6, 0.30, 0.9),
    (212, 40, 2.0, 'violet', 4.4, -3.4, 0.30, 0.95),
    (446, 24, 1.6, 'mint', 4.9, -1.8, 0.30, 0.9),
    (600, 86, 1.5, 'amber', 5.2, -0.9, 0.30, 0.9),
    (28, 104, 1.5, 'azure', 4.7, -2.9, 0.30, 0.9),
]

# Motes in 680x232 design space: (x, y, dx, dy, r, kind, dur, begin)
MOTES = [
    (120, 150, -14, -66, 1.8, 'gold', 11.5, -2.1),
    (232, 124, 10, -74, 1.4, 'azure', 12.8, -7.2),
    (330, 62, -8, -52, 1.3, 'rose', 13.6, -4.4),
    (492, 142, 14, -70, 1.7, 'mint', 11.9, -8.6),
    (596, 168, -10, -58, 1.4, 'violet', 12.6, -5.5),
    (414, 196, 6, -66, 1.6, 'amber', 13.2, -1.3),
    (86, 90, 12, -48, 1.2, 'mint', 12.2, -9.3),
    (560, 96, -10, -64, 1.2, 'gold', 12.9, -3.7),
]
SOFT_MOTES = [
    (232, 124, 10, -74, 1.4, 'rose', 12.8, -7.2),
    (414, 196, 6, -56, 1.5, 'gold', 13.2, -1.3),
    (86, 96, 10, -44, 1.2, 'mint', 12.2, -9.3),
]

PALETTES = {
    'dark': {
        'word': '#F4D084',
        'underline': '#8FC2FF',
        'ul_stars': ['#F4D084', '#8FC2FF', '#F7A6C4'],
        'circle': {
            'gold': '#F4D084', 'azure': '#8FC2FF', 'rose': '#F7A6C4',
            'mint': '#8AE3CC', 'violet': '#C4B2FF', 'amber': '#F7B27A',
        },
        'ring_op': {
            'gold': 0.55, 'azure': 0.46, 'rose': 0.42, 'mint': 0.44,
            'violet': 0.46,
        },
        'moon': '#F4D084', 'moon_stroke': '#FFF1C9', 'moon_stroke_op': 0.5,
        'star': {
            'gold': '#F4D084', 'azure': '#8FC2FF', 'rose': '#F7A6C4',
            'mint': '#8AE3CC', 'violet': '#C4B2FF', 'amber': '#F7B27A',
        },
        'mote': {
            'gold': '#F4D084', 'azure': '#8FC2FF', 'rose': '#F7A6C4',
            'mint': '#8AE3CC', 'violet': '#C4B2FF', 'amber': '#F7B27A',
        },
        'leaves': ['#3F9C86', '#5FBFA0'],
        'vein': '#BDEEDF',
    },
    'light': {
        'word': '#28488A',
        'underline': '#3E74D6',
        'ul_stars': ['#B98A36', '#3E74D6', '#C95288'],
        'circle': {
            'gold': '#B98A36', 'azure': '#3E74D6', 'rose': '#C95288',
            'mint': '#1F9B86', 'violet': '#7A63D9', 'amber': '#C9782E',
        },
        'ring_op': {
            'gold': 0.60, 'azure': 0.52, 'rose': 0.48, 'mint': 0.50,
            'violet': 0.52,
        },
        'moon': '#D9A441', 'moon_stroke': '#9A6E24', 'moon_stroke_op': 0.55,
        'star': {
            'gold': '#B98A36', 'azure': '#3E74D6', 'rose': '#C95288',
            'mint': '#1F9B86', 'violet': '#7A63D9', 'amber': '#C9782E',
        },
        'mote': {
            'gold': '#B98A36', 'azure': '#3E74D6', 'rose': '#C95288',
            'mint': '#1F9B86', 'violet': '#7A63D9', 'amber': '#C9782E',
        },
        'leaves': ['#2E8A75', '#48A98C'],
        'vein': '#C9F0E3',
    },
}


def star(cx, cy, r, pinch=0.20):
    k = r * pinch
    return (
        f'M{cx:.2f},{cy - r:.2f} '
        f'Q{cx + k:.2f},{cy - k:.2f} {cx + r:.2f},{cy:.2f} '
        f'Q{cx + k:.2f},{cy + k:.2f} {cx:.2f},{cy + r:.2f} '
        f'Q{cx - k:.2f},{cy + k:.2f} {cx - r:.2f},{cy:.2f} '
        f'Q{cx - k:.2f},{cy - k:.2f} {cx:.2f},{cy - r:.2f} Z'
    )


def twinkle(dur, begin, lo, hi):
    return (
        f'<animate attributeName="opacity" values="{lo};{hi};{lo}" '
        f'keyTimes="0;0.5;1" calcMode="spline" '
        f'keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur:g}s" begin="{begin:g}s" repeatCount="indefinite" />'
    )


def leaf(x, y, length, angle, fill, vein):
    d = (f'M0,0 C{-0.46 * length:.2f},{-0.24 * length:.2f} '
         f'{-0.40 * length:.2f},{-0.72 * length:.2f} 0,{-length:.2f} '
         f'C{0.40 * length:.2f},{-0.72 * length:.2f} '
         f'{0.46 * length:.2f},{-0.24 * length:.2f} 0,0 Z')
    line = f'M0,{-0.08 * length:.2f} L0,{-0.86 * length:.2f}'
    return (
        f'      <g transform="translate({x:.2f} {y:.2f}) rotate({angle:.1f})">'
        f'<path d="{d}" fill="{fill}" />'
        f'<path d="{line}" fill="none" stroke="{vein}" '
        f'stroke-width="{max(0.5, length * 0.045):.2f}" stroke-linecap="round" opacity="0.7" />'
        f'</g>'
    )


def magic_circle(cx, cy, Rc, pal, animate=True):
    ring = pal['circle']
    op = pal['ring_op']
    lines = []
    lines.append(
        f'    <circle cx="0" cy="0" r="{Rc:.2f}" fill="none" stroke="{ring["gold"]}" '
        f'stroke-width="{max(1.0, Rc * 0.014):.2f}" opacity="{op["gold"]}" />')
    lines.append(
        f'    <circle cx="0" cy="0" r="{Rc * 0.935:.2f}" fill="none" stroke="{ring["azure"]}" '
        f'stroke-width="{max(0.9, Rc * 0.011):.2f}" stroke-dasharray="{Rc * 0.05:.2f} {Rc * 0.07:.2f}" '
        f'opacity="{op["azure"]}" />')
    lines.append(
        f'    <circle cx="0" cy="0" r="{Rc * 0.80:.2f}" fill="none" stroke="{ring["rose"]}" '
        f'stroke-width="{max(0.8, Rc * 0.010):.2f}" stroke-dasharray="{Rc * 0.42:.2f} {Rc * 0.13:.2f}" '
        f'opacity="{op["rose"]}" />')
    for k in range(24):
        if k % 3 == 0:
            continue
        a = math.radians(k * 15.0)
        r1, r2 = Rc * 0.945, Rc * 1.025
        lines.append(
            f'    <line x1="{math.cos(a) * r1:.2f}" y1="{math.sin(a) * r1:.2f}" '
            f'x2="{math.cos(a) * r2:.2f}" y2="{math.sin(a) * r2:.2f}" '
            f'stroke="{ring["mint"]}" stroke-width="{max(0.8, Rc * 0.010):.2f}" '
            f'stroke-linecap="round" opacity="{op["mint"]}" />')
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        lines.append(
            f'    <circle cx="{math.cos(a) * Rc * 0.935:.2f}" cy="{math.sin(a) * Rc * 0.935:.2f}" '
            f'r="{max(1.0, Rc * 0.017):.2f}" fill="{ring["violet"]}" '
            f'opacity="{op["violet"]}" />')
    corner_colours = [ring['gold'], ring['azure'], ring['rose'], ring['mint']]
    for k in range(4):
        a = math.radians(k * 90.0)
        sx, sy = math.cos(a) * Rc, math.sin(a) * Rc
        extra = '' if animate else twinkle(4.2 + k * 0.35, -0.7 - k * 0.9, 0.55, 0.95)
        lines.append(
            f'    <path d="{star(sx, sy, Rc * 0.085)}" fill="{corner_colours[k]}" '
            f'opacity="{min(0.95, op["gold"] + 0.34):.2f}">{extra}</path>')
    diamond_colours = [
        (ring['amber'], 'gold'), (ring['violet'], 'violet'),
        (ring['mint'], 'mint'), (ring['rose'], 'rose'),
    ]
    for k in range(4):
        a = math.radians(k * 90.0 + 45.0)
        dx, dy = math.cos(a) * Rc, math.sin(a) * Rc
        s = Rc * 0.055
        col, key = diamond_colours[k]
        lines.append(
            f'    <path d="M{dx:.2f},{dy - s:.2f} L{dx + s:.2f},{dy:.2f} '
            f'L{dx:.2f},{dy + s:.2f} L{dx - s:.2f},{dy:.2f} Z" fill="none" '
            f'stroke="{col}" stroke-width="{max(0.8, Rc * 0.011):.2f}" '
            f'opacity="{min(0.9, op[key] + 0.18):.2f}" />')
    body = '\n'.join(lines)
    if not animate:
        return f'  <g transform="translate({cx:.2f} {cy:.2f})">\n{body}\n  </g>'
    return (
        f'  <g transform="translate({cx:.2f} {cy:.2f}) rotate(-3)">\n'
        f'    <g>\n'
        f'      <animateTransform attributeName="transform" type="rotate" values="-4;4;-4" '
        f'keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="15s" begin="-3s" repeatCount="indefinite" />\n'
        f'{body}\n'
        f'    </g>\n'
        f'  </g>'
    )


def build(V, theme, font, blossom_uri):
    pal = PALETTES[theme]
    W, H, fs = V['W'], V['H'], V['fs']
    word_w = text_width(WORD, fs, font)
    cap = font['cap'] * fs
    wc = V['wc'] * H
    baseline = wc + cap / 2
    Rc = cap * V['circle']
    cx = W / 2

    soft = bool(V.get('soft'))
    sx, sy = W / 680.0, H / 232.0
    ss = fs / 88.0

    stars_svg = []
    for x, y, r, kind, dur, begin, lo, hi in (SOFT_STARS if soft else STARS):
        px, py, pr = x * sx, y * sy, r * ss
        stars_svg.append(
            f'  <path d="{star(px, py, pr)}" fill="{pal["star"][kind]}">'
            f'{twinkle(dur, begin, lo, hi)}</path>')
    moon_x, moon_y, moon_r = V['moon']
    moon_svg = (
        f'  <circle cx="{moon_x:.2f}" cy="{moon_y:.2f}" r="{moon_r:.2f}" '
        f'fill="{pal["moon"]}" stroke="{pal["moon_stroke"]}" '
        f'stroke-width="{max(0.7, moon_r * 0.085):.2f}" '
        f'stroke-opacity="{pal["moon_stroke_op"]}" mask="url(#moonMask)" />'
    )

    half = word_w * V['ul']
    ul_y = baseline + V['ul_gap'] * fs
    us = V['ul_star']
    ul = pal['ul_stars']
    underline = (
        f'  <rect x="{cx - half:.2f}" y="{ul_y - 0.7:.2f}" width="{2 * half:.2f}" height="1.4" '
        f'rx="0.7" fill="{pal["underline"]}" />\n'
        f'  <path d="{star(cx, ul_y, us)}" fill="{ul[0]}">{twinkle(4.4, -0.8, 0.62, 1.0)}</path>\n'
        f'  <path d="{star(cx - us * 3.1, ul_y, us * 0.45)}" fill="{ul[1]}">{twinkle(4.4, -2.2, 0.35, 0.95)}</path>\n'
        f'  <path d="{star(cx + us * 3.1, ul_y, us * 0.45)}" fill="{ul[1]}">{twinkle(4.4, -2.2, 0.35, 0.95)}</path>\n'
        f'  <path d="{star(cx - us * 5.6, ul_y, us * 0.27)}" fill="{ul[2]}">{twinkle(4.4, -3.1, 0.28, 0.82)}</path>\n'
        f'  <path d="{star(cx + us * 5.6, ul_y, us * 0.27)}" fill="{ul[2]}">{twinkle(4.4, -3.1, 0.28, 0.82)}</path>'
    )

    fw = V['flower_w']
    fh = fw / FLOWER_ASPECT
    leaves = pal['leaves']
    flowers_svg = []
    for side, fx, dur, begin in ((-1, V['flower_x'][0], 9.4, -2.0),
                                 (1, V['flower_x'][1], 9.8, -5.0)):
        leaf_svg = '\n'.join([
            leaf(fx + 0.27 * fw * side, H + 1.5, 0.38 * fw, 52.0 * side,
                 leaves[0], pal['vein']),
            leaf(fx - 0.25 * fw * side, H + 1.5, 0.34 * fw, -42.0 * side,
                 leaves[1], pal['vein']),
        ])
        mirrored = side > 0
        inner = ('<g transform="scale(-1 1)"><use href="#blossom" /></g>'
                 if mirrored else '<use href="#blossom" />')
        flowers_svg.append(
            f'  <g>\n{leaf_svg}\n'
            f'    <g transform="translate({fx:.2f} {H})">\n'
            f'      <g>\n'
            f'        <animateTransform attributeName="transform" type="rotate" '
            f'values="{-V["sway"]:.2f};{V["sway"]:.2f};{-V["sway"]:.2f}" keyTimes="0;0.5;1" '
            f'calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
            f'dur="{dur:g}s" begin="{begin:g}s" repeatCount="indefinite" />\n'
            f'        {inner}\n'
            f'      </g>\n'
            f'    </g>\n'
            f'  </g>'
        )

    word = (
        f'  <text x="{cx:.2f}" y="{baseline:.2f}" text-anchor="middle" '
        f'font-family="\'Cinzel\', Georgia, \'Times New Roman\', serif" font-weight="{WEIGHT}" '
        f'font-size="{fs:g}" fill="{pal["word"]}">{WORD}</text>'
    )

    motes_svg = []
    for x, y, dx, dy, r, kind, dur, begin in (SOFT_MOTES if soft else MOTES):
        col = pal['mote'][kind]
        rr = r * ss
        motes_svg.append(
            f'  <g transform="translate({x * sx:.2f} {y * sy:.2f})">\n'
            f'    <g opacity="0">\n'
            f'      <animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{dx * sx:.2f} {dy * sy:.2f}" '
            f'dur="{dur:g}s" begin="{begin:g}s" repeatCount="indefinite" />\n'
            f'      <animate attributeName="opacity" values="0;0.92;0.92;0" keyTimes="0;0.18;0.68;1" '
            f'calcMode="spline" keySplines="0.3 0 0.6 1;0 0 1 1;0.4 0 0.7 1" '
            f'dur="{dur:g}s" begin="{begin:g}s" repeatCount="indefinite" />\n'
            f'      <path d="{star(0, 0, rr * 2.4)}" fill="{col}" />\n'
            f'      <circle r="{rr * 0.8:.2f}" fill="{col}" />\n'
            f'    </g>\n'
            f'  </g>')

    defs = (
        f'    <mask id="moonMask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">\n'
        f'      <rect x="0" y="0" width="{W}" height="{H}" fill="white" />\n'
        f'      <circle cx="{moon_x + moon_r * 0.44:.2f}" cy="{moon_y - moon_r * 0.26:.2f}" '
        f'r="{moon_r * 0.84:.2f}" fill="black" />\n'
        f'    </mask>\n'
        f'    <image id="blossom" x="{-fw / 2:.2f}" y="{-fh:.2f}" width="{fw:.2f}" height="{fh:.2f}" '
        f'preserveAspectRatio="none" href="{blossom_uri}" />'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        'role="img" aria-label="MOH23RD in a solid gold Cinzel wordmark over a colourful magical circle, '
        'with real blue moonweed blossoms from the anime in the bottom corners, a gold crescent moon and twinkling stars">\n'
        '  <title>MOH23RD</title>\n'
        f'  <style>\n    ' + font_face_css(font) + '\n  </style>\n'
        '  <defs>\n' + defs + '\n  </defs>\n'
        + magic_circle(cx, wc, Rc, pal, animate=not soft) + '\n'
        + '\n'.join(stars_svg) + '\n'
        + moon_svg + '\n'
        + underline + '\n'
        + '\n'.join(flowers_svg) + '\n'
        + word + '\n'
        + '\n'.join(motes_svg) + '\n'
        + '</svg>\n'
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    font = load_font('cinzel', WEIGHT, WORD)
    uris = {}
    for theme in ('dark', 'light'):
        path = FLOWERS / f'moonweed-{theme}.webp'
        if not path.exists():
            raise RuntimeError(f'Missing {path}. Run scripts/make-frieren-flowers.py first.')
        uris[theme] = ('data:image/webp;base64,'
                       + base64.b64encode(path.read_bytes()).decode('ascii'))
    for key, V in VARIANTS.items():
        suffix = f'-{key or "wide"}'
        for theme in ('dark', 'light'):
            svg = build(V, theme, font, uris[theme])
            (OUT / f'footer-{theme}{suffix}.svg').write_text(svg)
        print(f'footer{suffix}: {V["W"]}x{V["H"]}, {len(svg.encode())} bytes')


if __name__ == '__main__':
    main()
