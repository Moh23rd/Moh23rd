#!/usr/bin/env python3
"""Builds the Frieren divider: two solid lines with colourful four-point stars.

No gradients: the line is one flat azure colour, and the centre star and its
colourful companions twinkle slowly. The palette reads well on both light and
dark GitHub backgrounds. No emojis, no slashes.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren' / 'divider.svg'

W, H = 854, 18
LINE = '#4C7FE0'

# (x, y, r, colour, dur, begin, low, high)
STARS = [
    (427, 9, 6.2, '#C9963E', 4.2, -0.8, 0.60, 1.0),
    (401, 9, 2.8, '#D05C90', 4.2, -2.4, 0.35, 0.95),
    (453, 9, 2.8, '#279E8B', 4.2, -2.4, 0.35, 0.95),
    (385, 9, 1.7, '#7A63D9', 4.2, -3.3, 0.25, 0.80),
    (469, 9, 1.7, '#CC7A2E', 4.2, -3.3, 0.25, 0.80),
]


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
        f'dur="{dur}s" begin="{begin}s" repeatCount="indefinite" />'
    )


def build():
    left_w = 427 - 58 - 66
    right_x = 427 + 58
    star_svg = '\n'.join(
        f'    <path d="{star(x, y, r)}" fill="{col}">{twinkle(dur, begin, lo, hi)}</path>'
        for x, y, r, col, dur, begin, lo, hi in STARS)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="presentation">\n'
        f'  <g opacity="0">\n'
        f'    <animate attributeName="opacity" values="0;1;1" keyTimes="0;0.35;1" '
        f'dur="1.6s" begin="0s" fill="freeze" calcMode="spline" '
        f'keySplines="0.25 0.1 0.25 1;0 0 1 1" />\n'
        f'    <rect x="66" y="8.25" width="{left_w}" height="1.5" rx="0.75" fill="{LINE}" />\n'
        f'    <rect x="{right_x}" y="8.25" width="{left_w}" height="1.5" rx="0.75" fill="{LINE}" />\n'
        f'{star_svg}\n'
        f'  </g>\n'
        f'</svg>\n'
    )


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    svg = build()
    OUT.write_text(svg)
    print(f'divider.svg: {W}x{H}, {len(svg.encode())} bytes')


if __name__ == '__main__':
    main()
