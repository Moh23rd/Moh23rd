#!/usr/bin/env python3
"""Builds the Frieren MOH23RD footer: a moonlit garden with blue moon weed.

Inspired by Frieren: Beyond Journey's End: a silver-to-gold Cinzel wordmark
sits over a slowly swaying golden magic circle. Blue moon weed blossoms grow
from the bottom corners and glow in the night, a small gold crescent moon and
four-point stars twinkle above, and soft motes of light drift upward. Three
widths (wide, mid, narrow) and two themes (dark, light). Every animation is a
smooth loop so the narrow footer also converts cleanly to a 16 second GIF.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frieren_fontkit import load_font, font_face_css, text_width  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren'

WORD = 'MOH23RD'
WEIGHT = 700
WORD_CY = 0.465

VARIANTS = {
    '': {
        'W': 680, 'H': 232, 'fs': 88.0, 'wc': 0.465,
        'circle': 1.62, 'ul': 0.29, 'ul_gap': 0.22, 'ul_star': 5.2,
        'moon': (596.0, 42.0, 11.5),
        'R': 36.0,
        'plants': [
            # cx, cy, R, root_x, tilt, petals, seed, sway_amp, sway_dur, sway_begin, head_dur, head_begin
            (82.0, 181.0, 36.0, 62.0, -8.0, 7, 11, 1.15, 11.6, -1.4, 9.4, -2.0),
            (132.0, 212.0, 19.0, 121.0, 10.0, 6, 12, 0.90, 12.8, -6.1, 8.6, -4.2),
            (598.0, 181.0, 36.0, 618.0, 8.0, 7, 13, 1.15, 12.2, -7.6, 9.8, -5.0),
            (548.0, 212.0, 19.0, 559.0, -10.0, 6, 14, 0.90, 11.9, -3.2, 8.8, -1.5),
        ],
    },
    'mid': {
        'W': 560, 'H': 190, 'fs': 72.0, 'wc': 0.465,
        'circle': 1.62, 'ul': 0.29, 'ul_gap': 0.22, 'ul_star': 4.6,
        'moon': (488.0, 34.0, 9.2),
        'R': 28.0,
        'plants': [
            (68.0, 148.0, 28.0, 52.0, -8.0, 7, 21, 1.15, 11.6, -1.4, 9.4, -2.0),
            (108.0, 174.0, 15.0, 100.0, 10.0, 6, 22, 0.90, 12.8, -6.1, 8.6, -4.2),
            (492.0, 148.0, 28.0, 508.0, 8.0, 7, 23, 1.15, 12.2, -7.6, 9.8, -5.0),
            (452.0, 174.0, 15.0, 460.0, -10.0, 6, 24, 0.90, 11.9, -3.2, 8.8, -1.5),
        ],
    },
    'narrow': {
        'W': 340, 'H': 130, 'fs': 44.0, 'wc': 0.46,
        'circle': 1.62, 'ul': 0.29, 'ul_gap': 0.22, 'ul_star': 3.5,
        'moon': (306.0, 24.0, 6.4),
        'soft': True,
        'R': 18.5,
        'plants': [
            (48.0, 104.0, 18.5, 36.0, -7.0, 7, 31, 1.15, 11.6, -1.4, 9.4, -2.0),
            (88.0, 119.0, 9.0, 81.0, 10.0, 6, 32, 0.90, 12.8, -6.1, 8.6, -4.2),
            (292.0, 104.0, 18.5, 304.0, 7.0, 7, 33, 1.15, 12.2, -7.6, 9.8, -5.0),
            (252.0, 119.0, 9.0, 259.0, -10.0, 6, 34, 0.90, 11.9, -3.2, 8.8, -1.5),
        ],
    },
}

# Stars in 680x232 design space: (x, y, r, kind, dur, begin, lo, hi)
STARS = [
    (34, 30, 2.4, 'gold', 4.6, -1.2, 0.35, 1.0),
    (88, 24, 1.4, 'azure', 5.4, -3.1, 0.3, 0.9),
    (104, 60, 1.8, 'azure', 4.1, -2.0, 0.3, 0.85),
    (152, 26, 1.5, 'gold', 5.0, -0.4, 0.3, 0.95),
    (212, 52, 2.1, 'azure', 4.4, -2.6, 0.35, 0.95),
    (286, 20, 1.3, 'gold', 5.6, -4.4, 0.25, 0.85),
    (446, 24, 1.5, 'azure', 4.9, -1.8, 0.3, 0.9),
    (486, 52, 2.0, 'gold', 4.3, -3.6, 0.3, 0.95),
    (536, 30, 2.6, 'azure', 5.2, -0.9, 0.35, 1.0),
    (648, 108, 2.2, 'azure', 4.7, -2.9, 0.3, 0.95),
    (28, 116, 1.9, 'gold', 5.1, -4.9, 0.3, 0.9),
    (42, 164, 1.4, 'azure', 4.5, -1.5, 0.25, 0.85),
    (662, 64, 1.4, 'gold', 5.5, -3.8, 0.25, 0.85),
    (620, 198, 1.6, 'gold', 4.8, -2.2, 0.3, 0.9),
]

# Motes in 680x232 design space: (x, y, dx, dy, r, kind, dur, begin)
MOTES = [
    (120, 150, -14, -66, 1.8, 'gold', 11.5, -2.1),
    (232, 124, 10, -74, 1.4, 'azure', 12.8, -7.2),
    (330, 62, -8, -52, 1.3, 'azure', 13.6, -4.4),
    (492, 142, 14, -70, 1.7, 'gold', 11.9, -8.6),
    (596, 168, -10, -58, 1.4, 'azure', 12.6, -5.5),
    (414, 196, 6, -66, 1.6, 'gold', 13.2, -1.3),
    (86, 90, 12, -48, 1.2, 'azure', 12.2, -9.3),
    (560, 96, -10, -64, 1.2, 'gold', 12.9, -3.7),
]

# The narrow SVG becomes a 16 second GIF, so it carries fewer moving parts
# (a still magic circle with soft twinkles, 6 stars and 3 motes) to keep the
# GIF light while the wide and mid SVGs keep the full sky.
SOFT_STARS = [
    (34, 30, 2.6, 'gold', 4.6, -1.2, 0.35, 1.0),
    (104, 56, 1.8, 'azure', 5.1, -2.6, 0.3, 0.9),
    (212, 40, 2.0, 'gold', 4.4, -3.4, 0.3, 0.95),
    (446, 24, 1.6, 'azure', 4.9, -1.8, 0.3, 0.9),
    (600, 86, 1.5, 'gold', 5.2, -0.9, 0.3, 0.9),
    (28, 104, 1.5, 'azure', 4.7, -2.9, 0.3, 0.9),
]
SOFT_MOTES = [
    (232, 124, 10, -74, 1.4, 'azure', 12.8, -7.2),
    (414, 196, 6, -56, 1.5, 'gold', 13.2, -1.3),
    (86, 96, 10, -44, 1.2, 'azure', 12.2, -9.3),
]

PALETTES = {
    'dark': {
        'halo0': '#7FB2FF', 'halo1': '#E9C97F', 'halo_op': 0.20,
        'word': [(0.0, '#FFFFFF'), (0.46, '#DCE9FF'), (1.0, '#E8C77B')],
        'gold': '#E8C77B', 'azure': '#8CBBFF',
        'circle_gold_op': 0.48, 'circle_azure_op': 0.40,
        'ul_azure': '#7FB0FF', 'ul_gold': '#E8C77B', 'ul_hi': '#F6E7BE',
        'petal': [(0.0, '#21439A'), (0.42, '#3A72DD'), (0.78, '#76B1FF'), (1.0, '#C6E3FF')],
        'petal_edge': '#D9EBFF', 'petal_edge_op': 0.35,
        'vein': '#E3F0FF', 'vein_op': 0.38,
        'core': [(0.0, '#FFFDF2'), (0.55, '#F4DFA7'), (1.0, '#C9A14F')],
        'core_glow': '#FFE7A6', 'core_edge': '#9C7A35', 'stamen': '#FFE9A8',
        'stem': '#4E8E8B', 'stem_op': 0.85, 'leaf': '#569892', 'leaf_vein': '#9CCFC6',
        'glow': '#6FA8FF', 'glow_op': 0.30,
        'moon': [(0.0, '#FFF6DD'), (0.55, '#EBD08F'), (1.0, '#C9A14F')],
        'moon_stroke': '#F7E6BC', 'moon_stroke_op': 0.35,
        'star_gold': '#F2D590', 'star_azure': '#8FC0FF',
        'mote_gold': '#F6E2AE', 'mote_azure': '#9CC8FF',
    },
    'light': {
        'halo0': '#5B91E8', 'halo1': '#C99A45', 'halo_op': 0.13,
        'word': [(0.0, '#233A66'), (0.50, '#3A5C98'), (1.0, '#9E6F22')],
        'gold': '#B4852E', 'azure': '#3D73D0',
        'circle_gold_op': 0.46, 'circle_azure_op': 0.34,
        'ul_azure': '#3D73D0', 'ul_gold': '#B4852E', 'ul_hi': '#D9B56A',
        'petal': [(0.0, '#24468F'), (0.42, '#3768C2'), (0.78, '#6B9BE8'), (1.0, '#A8C8F5')],
        'petal_edge': '#E8F2FF', 'petal_edge_op': 0.40,
        'vein': '#EDF4FF', 'vein_op': 0.42,
        'core': [(0.0, '#FFFDF2'), (0.55, '#F4DFA7'), (1.0, '#C9A14F')],
        'core_glow': '#FFE7A6', 'core_edge': '#9C7A35', 'stamen': '#FFE9A8',
        'stem': '#3C7C76', 'stem_op': 0.88, 'leaf': '#4A8B80', 'leaf_vein': '#B7DED4',
        'glow': '#5E96F0', 'glow_op': 0.18,
        'moon': [(0.0, '#F3D48C'), (0.6, '#D2A64E'), (1.0, '#B0802E')],
        'moon_stroke': '#9A6E24', 'moon_stroke_op': 0.45,
        'star_gold': '#BF9240', 'star_azure': '#4B82DC',
        'mote_gold': '#C99B45', 'mote_azure': '#5E93E8',
    },
}


def esc(text):
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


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
    mid = (lo + hi) / 2
    return (
        f'<animate attributeName="opacity" values="{lo};{hi};{lo}" '
        f'keyTimes="0;0.5;1" calcMode="spline" '
        f'keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur:g}s" begin="{begin:g}s" repeatCount="indefinite" />'
    )


def cubic_point(p0, p1, p2, p3, t):
    mt = 1 - t
    x = mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0]
    y = mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]
    dx = 3 * mt * mt * (p1[0] - p0[0]) + 6 * mt * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0])
    dy = 3 * mt * mt * (p1[1] - p0[1]) + 6 * mt * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1])
    return x, y, math.degrees(math.atan2(dy, dx))


def petal_path(R):
    return (
        f'M0,{-0.16 * R:.2f} '
        f'C{-0.66 * R:.2f},{-0.34 * R:.2f} {-0.80 * R:.2f},{-0.72 * R:.2f} {-0.12 * R:.2f},{-0.97 * R:.2f} '
        f'Q0,{-1.045 * R:.2f} {0.12 * R:.2f},{-0.97 * R:.2f} '
        f'C{0.80 * R:.2f},{-0.72 * R:.2f} {0.66 * R:.2f},{-0.34 * R:.2f} 0,{-0.16 * R:.2f} Z'
    )


def petal_whorl(R, pal, seed, count, scale, rot):
    rng = random.Random(seed)
    parts = []
    for k in range(count):
        ang = rot + k * 360.0 / count + rng.uniform(-2.4, 2.4)
        s = scale * rng.uniform(0.955, 1.04)
        parts.append(
            f'<g transform="rotate({ang:.2f}) scale({s:.3f})">'
            f'<path d="{petal_path(R)}" fill="url(#petal)" stroke="{pal["petal_edge"]}" '
            f'stroke-width="{max(0.5, R * 0.018):.2f}" stroke-opacity="{pal["petal_edge_op"]}" />'
            f'<path d="M0,{-0.26 * R:.2f} Q{0.035 * R:.2f},{-0.60 * R:.2f} 0,{-0.88 * R:.2f}" '
            f'fill="none" stroke="{pal["vein"]}" stroke-width="{max(0.55, R * 0.028):.2f}" '
            f'stroke-linecap="round" opacity="{pal["vein_op"]}" />'
            f'</g>'
        )
    return '\n'.join(parts)


def blossom(cx, cy, R, pal, *, petals, seed, tilt, head_dur, head_begin, soft=False):
    inner_count = max(5, petals - 1)
    inner = petal_whorl(R, pal, seed * 7 + 2, inner_count, 0.72, 180.0 / inner_count)
    outer = petal_whorl(R, pal, seed * 7 + 1, petals, 1.0, 0.0)
    stamens = []
    for k in range(5):
        a = math.radians(-90 + k * 72 + 12)
        sx = math.cos(a) * R * 0.285
        sy = math.sin(a) * R * 0.285
        stamens.append(
            f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{max(0.6, R * 0.032):.2f}" '
            f'fill="{pal["stamen"]}" opacity="0.90" />')
    head_amp = 1.0 if soft else 2.8
    glow = '' if soft else (
        f'    <circle r="{R * 1.9:.2f}" fill="url(#glow)" opacity="{pal["glow_op"]}" />\n')
    return (
        f'<g transform="translate({cx:.2f} {cy:.2f})">\n'
        f'  <g opacity="0.97">\n'
        f'    <animateTransform attributeName="transform" type="rotate" '
        f'values="{tilt - head_amp:.2f};{tilt + head_amp:.2f};{tilt - head_amp:.2f}" keyTimes="0;0.5;1" '
        f'calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{head_dur:g}s" begin="{head_begin:g}s" repeatCount="indefinite" />\n'
        f'{glow}'
        f'{inner}\n{outer}\n'
        f'    <circle r="{R * 0.36:.2f}" fill="url(#coreGlow)" />\n'
        + '\n'.join('    ' + s for s in stamens) + '\n'
        f'    <circle r="{R * 0.20:.2f}" fill="url(#core)" stroke="{pal["core_edge"]}" '
        f'stroke-width="{max(0.7, R * 0.022):.2f}" />\n'
        f'    <circle r="{R * 0.085:.2f}" fill="#FFF9E8" opacity="0.85" />\n'
        f'  </g>\n'
        f'</g>'
    )


def leaf(x, y, L, ang, pal, flip=1):
    d = (f'M0,0 C{-0.46 * L:.2f},{-0.24 * L:.2f} {-0.40 * L:.2f},{-0.72 * L:.2f} 0,{-L:.2f} '
         f'C{0.40 * L:.2f},{-0.72 * L:.2f} {0.46 * L:.2f},{-0.24 * L:.2f} 0,0 Z')
    vein = f'M0,{-0.07 * L:.2f} L0,{-0.88 * L:.2f}'
    return (
        f'<g transform="translate({x:.2f} {y:.2f}) rotate({ang:.1f})">'
        f'<path d="{d}" fill="{pal["leaf"]}" opacity="0.88" />'
        f'<path d="{vein}" fill="none" stroke="{pal["leaf_vein"]}" '
        f'stroke-width="{max(0.5, L * 0.035):.2f}" stroke-linecap="round" opacity="0.5" />'
        f'</g>'
    )


def plant(H, cx, cy, R, root_x, tilt, petals, seed, sway_amp, sway_dur, sway_begin,
          head_dur, head_begin, pal, soft=False):
    root_y = H + 2.0
    p0 = (root_x, root_y)
    p3 = (cx, cy + R * 0.10)
    p1 = (root_x + (cx - root_x) * 0.12, root_y - (root_y - cy) * 0.45)
    p2 = (cx + (root_x - cx) * 0.34, cy + R * 0.95)
    stem = (f'M{p0[0]:.2f},{p0[1]:.2f} C{p1[0]:.2f},{p1[1]:.2f} '
            f'{p2[0]:.2f},{p2[1]:.2f} {p3[0]:.2f},{p3[1]:.2f}')
    leaves = []
    for i, (t, side, size) in enumerate([(0.30, -1 if root_x < cx else 1, 0.86),
                                          (0.56, 1 if root_x < cx else -1, 0.72)]):
        lx, ly, tang = cubic_point(p0, p1, p2, p3, t)
        ang = tang + 90.0 + side * 44.0
        leaves.append(leaf(lx, ly, R * size, ang, pal))
    if soft:
        sway = ''
    else:
        sway = (
            f'  <animateTransform attributeName="transform" type="rotate" '
            f'values="{-sway_amp:.2f} {root_x:.2f} {root_y:.2f};{sway_amp:.2f} {root_x:.2f} {root_y:.2f};'
            f'{-sway_amp:.2f} {root_x:.2f} {root_y:.2f}" keyTimes="0;0.5;1" calcMode="spline" '
            f'keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="{sway_dur:g}s" begin="{sway_begin:g}s" '
            f'repeatCount="indefinite" />\n')
    return (
        f'<g>\n'
        f'{sway}'
        f'  <path d="{stem}" fill="none" stroke="{pal["stem"]}" '
        f'stroke-width="{max(1.6, R * 0.085):.2f}" stroke-linecap="round" opacity="{pal["stem_op"]}" />\n'
        + '\n'.join('  ' + l for l in leaves) + '\n'
        + blossom(cx, cy, R, pal, petals=petals, seed=seed, tilt=tilt,
                  head_dur=head_dur, head_begin=head_begin, soft=soft) + '\n'
        f'</g>'
    )


def magic_circle(cx, cy, Rc, pal, animate=True):
    lines = []
    lines.append(
        f'    <circle cx="0" cy="0" r="{Rc:.2f}" fill="none" stroke="{pal["gold"]}" '
        f'stroke-width="{max(1.0, Rc * 0.013):.2f}" opacity="{pal["circle_gold_op"]}" />')
    lines.append(
        f'    <circle cx="0" cy="0" r="{Rc * 0.935:.2f}" fill="none" stroke="{pal["azure"]}" '
        f'stroke-width="{max(0.9, Rc * 0.011):.2f}" stroke-dasharray="{Rc * 0.05:.2f} {Rc * 0.07:.2f}" '
        f'opacity="{pal["circle_azure_op"]}" />')
    lines.append(
        f'    <circle cx="0" cy="0" r="{Rc * 0.80:.2f}" fill="none" stroke="{pal["gold"]}" '
        f'stroke-width="{max(0.8, Rc * 0.009):.2f}" stroke-dasharray="{Rc * 0.42:.2f} {Rc * 0.13:.2f}" '
        f'opacity="{pal["circle_gold_op"] * 0.72:.2f}" />')
    for k in range(24):
        if k % 3 == 0:
            continue
        a = math.radians(k * 15.0)
        r1, r2 = Rc * 0.945, Rc * 1.025
        lines.append(
            f'    <line x1="{math.cos(a) * r1:.2f}" y1="{math.sin(a) * r1:.2f}" '
            f'x2="{math.cos(a) * r2:.2f}" y2="{math.sin(a) * r2:.2f}" '
            f'stroke="{pal["gold"]}" stroke-width="{max(0.8, Rc * 0.010):.2f}" '
            f'stroke-linecap="round" opacity="{pal["circle_gold_op"] * 0.9:.2f}" />')
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        lines.append(
            f'    <circle cx="{math.cos(a) * Rc * 0.935:.2f}" cy="{math.sin(a) * Rc * 0.935:.2f}" '
            f'r="{max(1.0, Rc * 0.016):.2f}" fill="{pal["azure"]}" '
            f'opacity="{pal["circle_azure_op"]}" />')
    for k in range(4):
        a = math.radians(k * 90.0)
        sx, sy = math.cos(a) * Rc, math.sin(a) * Rc
        if animate:
            extra = ''
        else:
            extra = twinkle(4.2 + k * 0.35, -0.7 - k * 0.9, 0.55, 0.95)
        lines.append(
            f'    <path d="{star(sx, sy, Rc * 0.082)}" fill="{pal["gold"]}" '
            f'opacity="{min(0.95, pal["circle_gold_op"] + 0.34):.2f}">{extra}</path>')
    for k in range(4):
        a = math.radians(k * 90.0 + 45.0)
        dx, dy = math.cos(a) * Rc, math.sin(a) * Rc
        s = Rc * 0.052
        lines.append(
            f'    <path d="M{dx:.2f},{dy - s:.2f} L{dx + s:.2f},{dy:.2f} '
            f'L{dx:.2f},{dy + s:.2f} L{dx - s:.2f},{dy:.2f} Z" fill="none" '
            f'stroke="{pal["azure"]}" stroke-width="{max(0.8, Rc * 0.010):.2f}" '
            f'opacity="{pal["circle_azure_op"]}" />')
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


def build(V, theme, font, word_b64):
    pal = PALETTES[theme]
    W, H, fs = V['W'], V['H'], V['fs']
    word_w = text_width(WORD, fs, font)
    cap = font['cap'] * fs
    wc = V['wc'] * H
    baseline = wc + cap / 2
    ink_top = baseline - cap
    Rc = cap * V['circle']
    cx = W / 2

    # Sky elements scaled from the 680x232 design.
    soft = bool(V.get('soft'))
    sx, sy = W / 680.0, H / 232.0
    ss = fs / 88.0
    stars_svg = []
    for x, y, r, kind, dur, begin, lo, hi in (SOFT_STARS if soft else STARS):
        col = pal['star_gold'] if kind == 'gold' else pal['star_azure']
        px, py, pr = x * sx, y * sy, r * ss
        stars_svg.append(
            f'  <path d="{star(px, py, pr)}" fill="{col}">{twinkle(dur, begin, lo, hi)}</path>')
    moon_x, moon_y, moon_r = V['moon']
    moon_glow = '' if soft else (
        f'  <circle cx="{moon_x:.2f}" cy="{moon_y:.2f}" r="{moon_r * 3.0:.2f}" fill="url(#moonGlow)" opacity="0.55" />\n')
    moon_svg = (
        moon_glow
        + f'  <circle cx="{moon_x:.2f}" cy="{moon_y:.2f}" r="{moon_r:.2f}" fill="url(#moon)" '
        f'stroke="{pal["moon_stroke"]}" stroke-width="{max(0.7, moon_r * 0.085):.2f}" '
        f'stroke-opacity="{pal["moon_stroke_op"]}" mask="url(#moonMask)" />'
    )

    half = word_w * V['ul']
    ul_y = baseline + V['ul_gap'] * fs
    us = V['ul_star']
    underline = (
        f'  <rect x="{cx - half:.2f}" y="{ul_y - 0.7:.2f}" width="{2 * half:.2f}" height="1.4" fill="url(#ul)" />\n'
        f'  <path d="{star(cx, ul_y, us)}" fill="{pal["gold"]}">{twinkle(4.4, -0.8, 0.62, 1.0)}</path>\n'
        f'  <path d="{star(cx - us * 3.1, ul_y, us * 0.45)}" fill="{pal["azure"]}">{twinkle(4.4, -2.2, 0.35, 0.95)}</path>\n'
        f'  <path d="{star(cx + us * 3.1, ul_y, us * 0.45)}" fill="{pal["azure"]}">{twinkle(4.4, -2.2, 0.35, 0.95)}</path>\n'
        f'  <path d="{star(cx - us * 5.6, ul_y, us * 0.27)}" fill="{pal["gold"]}">{twinkle(4.4, -3.1, 0.28, 0.82)}</path>\n'
        f'  <path d="{star(cx + us * 5.6, ul_y, us * 0.27)}" fill="{pal["gold"]}">{twinkle(4.4, -3.1, 0.28, 0.82)}</path>'
    )

    plants_svg = []
    static_glows = []
    for (pcx, pcy, R, root_x, tilt, petals, seed, amp, sdur, sbegin, hdur, hbegin) in V['plants']:
        plants_svg.append(plant(H, pcx, pcy, R, root_x, tilt, petals, seed, amp, sdur, sbegin,
                                hdur, hbegin, pal, soft=soft))

    motes_svg = []
    for x, y, dx, dy, r, kind, dur, begin in (SOFT_MOTES if soft else MOTES):
        col = pal['mote_gold'] if kind == 'gold' else pal['mote_azure']
        motes_svg.append(
            f'  <g transform="translate({x * sx:.2f} {y * sy:.2f})">\n'
            f'    <g opacity="0">\n'
            f'      <animateTransform attributeName="transform" type="translate" values="0 0;{dx * sx:.2f} {dy * sy:.2f}" '
            f'dur="{dur:g}s" begin="{begin:g}s" repeatCount="indefinite" />\n'
            f'      <animate attributeName="opacity" values="0;0.85;0.85;0" keyTimes="0;0.18;0.68;1" '
            f'calcMode="spline" keySplines="0.3 0 0.6 1;0 0 1 1;0.4 0 0.7 1" '
            f'dur="{dur:g}s" begin="{begin:g}s" repeatCount="indefinite" />\n'
            f'      <circle r="{r * ss * 3.2:.2f}" fill="url(#moteGlow)" opacity="0.5" />\n'
            f'      <circle r="{r * ss:.2f}" fill="{col}" />\n'
            f'    </g>\n'
            f'  </g>')

    word_grad = '\n'.join(
        f'      <stop offset="{off:.2f}" stop-color="{col}" />' for off, col in pal['word'])
    petal_grad = '\n'.join(
        f'      <stop offset="{off:.2f}" stop-color="{col}" />' for off, col in pal['petal'])
    core_grad = '\n'.join(
        f'      <stop offset="{off:.2f}" stop-color="{col}" />' for off, col in pal['core'])
    moon_grad = '\n'.join(
        f'      <stop offset="{off:.2f}" stop-color="{col}" />' for off, col in pal['moon'])

    defs = (
        f'    <linearGradient id="word" gradientUnits="userSpaceOnUse" x1="0" y1="{ink_top:.2f}" x2="0" y2="{baseline:.2f}">\n'
        f'{word_grad}\n    </linearGradient>\n'
        f'    <linearGradient id="ul" gradientUnits="userSpaceOnUse" x1="{cx - half:.2f}" y1="0" x2="{cx + half:.2f}" y2="0">\n'
        f'      <stop offset="0" stop-color="{pal["ul_azure"]}" stop-opacity="0" />\n'
        f'      <stop offset="0.30" stop-color="{pal["ul_azure"]}" stop-opacity="0.7" />\n'
        f'      <stop offset="0.45" stop-color="{pal["ul_gold"]}" stop-opacity="0.95" />\n'
        f'      <stop offset="0.50" stop-color="{pal["ul_hi"]}" stop-opacity="1" />\n'
        f'      <stop offset="0.55" stop-color="{pal["ul_gold"]}" stop-opacity="0.95" />\n'
        f'      <stop offset="0.70" stop-color="{pal["ul_azure"]}" stop-opacity="0.7" />\n'
        f'      <stop offset="1" stop-color="{pal["ul_azure"]}" stop-opacity="0" />\n'
        f'    </linearGradient>\n'
        f'    <linearGradient id="petal" x1="0" y1="1" x2="0" y2="0">\n{petal_grad}\n    </linearGradient>\n'
        f'    <radialGradient id="core" cx="0.42" cy="0.36" r="0.7">\n{core_grad}\n    </radialGradient>\n'
        f'    <radialGradient id="coreGlow">\n'
        f'      <stop offset="0" stop-color="{pal["core_glow"]}" stop-opacity="0.55" />\n'
        f'      <stop offset="1" stop-color="{pal["core_glow"]}" stop-opacity="0" />\n'
        f'    </radialGradient>\n'
        f'    <radialGradient id="glow">\n'
        f'      <stop offset="0" stop-color="{pal["glow"]}" stop-opacity="0.6" />\n'
        f'      <stop offset="1" stop-color="{pal["glow"]}" stop-opacity="0" />\n'
        f'    </radialGradient>\n'
        f'    <radialGradient id="moteGlow">\n'
        f'      <stop offset="0" stop-color="{pal["core_glow"]}" stop-opacity="0.7" />\n'
        f'      <stop offset="1" stop-color="{pal["core_glow"]}" stop-opacity="0" />\n'
        f'    </radialGradient>\n'
        f'    <radialGradient id="moonGlow">\n'
        f'      <stop offset="0" stop-color="{pal["core_glow"]}" stop-opacity="0.5" />\n'
        f'      <stop offset="1" stop-color="{pal["core_glow"]}" stop-opacity="0" />\n'
        f'    </radialGradient>\n'
        f'    <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">\n'
        f'      <stop offset="0" stop-color="{pal["halo0"]}" stop-opacity="{pal["halo_op"]}" />\n'
        f'      <stop offset="0.55" stop-color="{pal["halo1"]}" stop-opacity="{pal["halo_op"] * 0.45:.3f}" />\n'
        f'      <stop offset="1" stop-color="{pal["halo1"]}" stop-opacity="0" />\n'
        f'    </radialGradient>\n'
        f'    <linearGradient id="moon" gradientUnits="userSpaceOnUse" x1="0" y1="{moon_y - moon_r:.2f}" x2="0" y2="{moon_y + moon_r:.2f}">\n'
        f'{moon_grad}\n    </linearGradient>\n'
        f'    <mask id="moonMask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">\n'
        f'      <rect x="0" y="0" width="{W}" height="{H}" fill="white" />\n'
        f'      <circle cx="{moon_x + moon_r * 0.44:.2f}" cy="{moon_y - moon_r * 0.26:.2f}" r="{moon_r * 0.84:.2f}" fill="black" />\n'
        f'    </mask>'
    )

    halo = ''
    if not soft:
        halo = (
            f'  <ellipse cx="{cx:.2f}" cy="{wc:.2f}" rx="{word_w * 0.62:.2f}" ry="{cap * 1.55:.2f}" fill="url(#halo)" />'
        )
    word = (
        f'  <text x="{cx:.2f}" y="{baseline:.2f}" text-anchor="middle" '
        f'font-family="\'Cinzel\', Georgia, \'Times New Roman\', serif" font-weight="{WEIGHT}" '
        f'font-size="{fs:g}" fill="url(#word)">{WORD}</text>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        'role="img" aria-label="MOH23RD in a silver and gold Cinzel wordmark over a golden magic circle, '
        'with glowing blue moon weed blossoms in the bottom corners, a gold crescent moon and twinkling stars">\n'
        '  <style>\n    ' + font_face_css(font) + '\n  </style>\n'
        '  <defs>\n' + defs + '\n  </defs>\n'
        + (halo + '\n' if halo else '')
        + magic_circle(cx, wc, Rc, pal, animate=not soft) + '\n'
        + '\n'.join(stars_svg) + '\n'
        + moon_svg + '\n'
        + underline + '\n'
        + '\n'.join(static_glows) + ('\n' if static_glows else '')
        + '  <g>\n' + '\n'.join(plants_svg) + '\n  </g>\n'
        + word + '\n'
        + '\n'.join(motes_svg) + '\n'
        + '</svg>\n'
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    font = load_font('cinzel', WEIGHT, WORD)
    for key, V in VARIANTS.items():
        suffix = f'-{key or "wide"}'
        for theme in ('dark', 'light'):
            svg = build(V, theme, font, font['b64'])
            (OUT / f'footer-{theme}{suffix}.svg').write_text(svg)
        print(f'footer{suffix}: {V["W"]}x{V["H"]}, {len(svg.encode())} bytes')


if __name__ == '__main__':
    main()
