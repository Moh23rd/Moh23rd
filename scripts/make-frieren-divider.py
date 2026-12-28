#!/usr/bin/env python3
"""Builds the Frieren divider: a thin azure-to-gold line with a four-point star.

The line fades to transparent at both ends so it blends into the page on both
light and dark themes. The centre star and its two small companions twinkle
slowly. No emojis, no slashes.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren' / 'divider.svg'

W, H = 854, 18
GOLD = '#D6A84F'
AZURE = '#5E96F0'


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
    cx = W / 2
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="presentation">\n'
        f'  <defs>\n'
        f'    <linearGradient id="line" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">\n'
        f'      <stop offset="0" stop-color="{AZURE}" stop-opacity="0" />\n'
        f'      <stop offset="0.18" stop-color="{AZURE}" stop-opacity="0.7" />\n'
        f'      <stop offset="0.42" stop-color="{GOLD}" stop-opacity="1" />\n'
        f'      <stop offset="0.5" stop-color="#F0D9A0" stop-opacity="1" />\n'
        f'      <stop offset="0.58" stop-color="{GOLD}" stop-opacity="1" />\n'
        f'      <stop offset="0.82" stop-color="{AZURE}" stop-opacity="0.7" />\n'
        f'      <stop offset="1" stop-color="{AZURE}" stop-opacity="0" />\n'
        f'    </linearGradient>\n'
        f'  </defs>\n'
        f'  <g opacity="0">\n'
        f'    <animate attributeName="opacity" values="0;1;1" keyTimes="0;0.35;1" '
        f'dur="1.6s" begin="0s" fill="freeze" calcMode="spline" keySplines="0.25 0.1 0.25 1;0 0 1 1" />\n'
        f'    <rect x="0" y="8.3" width="{W}" height="1.4" fill="url(#line)" />\n'
        f'    <path d="{star(cx, 9, 5.8)}" fill="{GOLD}">{twinkle(4.2, -0.8, 0.6, 1.0)}</path>\n'
        f'    <path d="{star(cx - 23, 9, 2.5)}" fill="{AZURE}">{twinkle(4.2, -2.4, 0.35, 0.95)}</path>\n'
        f'    <path d="{star(cx + 23, 9, 2.5)}" fill="{AZURE}">{twinkle(4.2, -2.4, 0.35, 0.95)}</path>\n'
        f'    <path d="{star(cx - 39, 9, 1.5)}" fill="{GOLD}">{twinkle(4.2, -3.3, 0.25, 0.8)}</path>\n'
        f'    <path d="{star(cx + 39, 9, 1.5)}" fill="{GOLD}">{twinkle(4.2, -3.3, 0.25, 0.8)}</path>\n'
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
