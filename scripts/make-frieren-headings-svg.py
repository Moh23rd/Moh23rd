#!/usr/bin/env python3
"""Builds the Frieren section heading SVGs.

Two headings (the MOH23RD wordmark and the GITHUB STATS label) in the Frieren
palette: Cinzel Bold (SIL OFL) with an azure-to-gold gradient and small
four-point stars that twinkle beside the words. Each heading fades in from the
left with a clip reveal, then stays in place. The SVGs use one palette that
reads well on both white and dark GitHub backgrounds.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frieren_fontkit import load_font, font_face_css, text_width  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren' / 'headings'

WEIGHT = 700
TEXT_GOLD = '#D8AB52'
STAR_AZURE = '#5E96F0'
GRADIENT = [
    (0.00, '#3C76DB'),
    (0.24, '#7DAFF8'),
    (0.43, '#CFA049'),
    (0.50, '#DDB45C'),
    (0.57, '#CFA049'),
    (0.76, '#7DAFF8'),
    (1.00, '#3C76DB'),
]

HEADINGS = {
    'moh23rd': {
        'text': 'MOH23RD', 'W': 560, 'H': 60, 'fs': 50.0, 'ls': 7.0,
        'gold_r': 5.4, 'azure_r': 2.9, 'dur': 2.0,
    },
    'github-stats': {
        'text': 'GITHUB STATS', 'W': 680, 'H': 56, 'fs': 42.0, 'ls': 6.0,
        'gold_r': 4.8, 'azure_r': 2.6, 'dur': 1.8,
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
        f'dur="{dur}s" begin="{begin}s" repeatCount="indefinite" />'
    )


def build(key, V, font):
    text = V['text']
    W, H, fs, ls = V['W'], V['H'], V['fs'], V['ls']
    tracked = text_width(text, fs, font) + ls * (len(text) - 1)
    left = (W - tracked) / 2
    baseline = round(H / 2 + font['cap'] * fs / 2, 2)
    mid_y = baseline - font['cap'] * fs * 0.42
    hw = tracked / 2
    cx = W / 2
    reveal_w = tracked + 26
    grad = '\n'.join(
        f'      <stop offset="{off:.2f}" stop-color="{col}" />' for off, col in GRADIENT)
    stars = [
        (cx - hw - 30, mid_y, V['gold_r'], TEXT_GOLD, 3.8, -0.6, 0.55, 1.0),
        (cx + hw + 30, mid_y, V['gold_r'], TEXT_GOLD, 3.8, -2.5, 0.55, 1.0),
        (cx - hw - 47, mid_y - 11, V['azure_r'], STAR_AZURE, 4.7, -1.8, 0.38, 0.95),
        (cx + hw + 47, mid_y - 11, V['azure_r'], STAR_AZURE, 4.7, -3.6, 0.38, 0.95),
        (cx - hw - 49, mid_y + 9, V['azure_r'] * 0.72, STAR_AZURE, 5.2, -3.0, 0.30, 0.80),
        (cx + hw + 49, mid_y + 9, V['azure_r'] * 0.72, STAR_AZURE, 5.2, -0.2, 0.30, 0.80),
    ]
    star_svg = '\n'.join(
        f'  <path d="{star(x, y, r)}" fill="{col}">{twinkle(dur, begin, lo, hi)}</path>'
        for x, y, r, col, dur, begin, lo, hi in stars)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-label="{text.title()}">\n'
        f'  <style>\n    {font_face_css(font)}\n  </style>\n'
        f'  <defs>\n'
        f'    <linearGradient id="word" gradientUnits="userSpaceOnUse" '
        f'x1="{left:.2f}" y1="0" x2="{left + tracked:.2f}" y2="0">\n{grad}\n'
        f'    </linearGradient>\n'
        f'    <clipPath id="reveal">\n'
        f'      <rect x="{left - 13:.2f}" y="0" width="0" height="{H}">\n'
        f'        <animate attributeName="width" values="0;{reveal_w:.2f}" '
        f'keyTimes="0;1" dur="{V["dur"]:.2f}s" begin="0.15s" fill="freeze" '
        f'calcMode="spline" keySplines="0.25 0.1 0.25 1" />\n'
        f'      </rect>\n'
        f'    </clipPath>\n'
        f'  </defs>\n'
        f'{star_svg}\n'
        f'  <g clip-path="url(#reveal)">\n'
        f'    <text x="{cx:.2f}" y="{baseline:.2f}" text-anchor="middle" '
        f'font-family="\'Cinzel\', Georgia, \'Times New Roman\', serif" font-weight="{WEIGHT}" '
        f'font-size="{fs:g}" letter-spacing="{ls:g}" fill="url(#word)">{text}</text>\n'
        f'  </g>\n'
        f'</svg>\n'
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chars = ''.join(sorted(set(''.join(V['text'] for V in HEADINGS.values()))))
    font = load_font('cinzel', WEIGHT, chars)
    for key, V in HEADINGS.items():
        svg = build(key, V, font)
        (OUT / f'{key}.svg').write_text(svg)
        print(f'{key}.svg: {V["W"]}x{V["H"]}, {len(svg.encode())} bytes')


if __name__ == '__main__':
    main()
