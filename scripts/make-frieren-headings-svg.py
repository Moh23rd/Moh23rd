#!/usr/bin/env python3
"""Builds the Frieren section heading SVGs.

Two headings (the MOH23RD wordmark and the GITHUB STATS label) for the dark and
light themes: Cinzel Bold (SIL OFL) in one solid colour per heading, with no
gradients, and colourful four-point stars that twinkle beside the words. Each
heading fades in from the left with a clip reveal, then stays in place. The
clip starts fully open, so the word stays visible where SVG animation does not
run (such as the GitHub mobile app) and the animation only closes it briefly.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frieren_fontkit import load_font, font_face_css, text_width  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren' / 'headings'

WEIGHT = 700

THEMES = {
    'dark': {
        'moh23rd': '#8FC2FF',
        'github-stats': '#F4D084',
        'stars': ['#F4D084', '#8FC2FF', '#F7A6C4', '#8AE3CC', '#C4B2FF', '#F7B27A'],
    },
    'light': {
        'moh23rd': '#2F62C6',
        'github-stats': '#B17B1F',
        'stars': ['#C9963E', '#3E74D6', '#D05C90', '#279E8B', '#7A63D9', '#CC7A2E'],
    },
}

HEADINGS = {
    'moh23rd': {
        'text': 'MOH23RD', 'W': 560, 'H': 60, 'fs': 50.0, 'ls': 7.0,
        'big_r': 5.4, 'small_r': 2.9, 'dur': 2.0,
    },
    'github-stats': {
        'text': 'GITHUB STATS', 'W': 680, 'H': 56, 'fs': 42.0, 'ls': 6.0,
        'big_r': 4.8, 'small_r': 2.6, 'dur': 1.8,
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


def build(key, V, font, theme):
    text = V['text']
    palette = THEMES[theme]
    W, H, fs, ls = V['W'], V['H'], V['fs'], V['ls']
    tracked = text_width(text, fs, font) + ls * (len(text) - 1)
    left = (W - tracked) / 2
    baseline = round(H / 2 + font['cap'] * fs / 2, 2)
    mid_y = baseline - font['cap'] * fs * 0.42
    hw = tracked / 2
    cx = W / 2
    reveal_w = tracked + 26
    big, small = V['big_r'], V['small_r']
    # Three stars on each side, each a different solid colour.
    stars = [
        (cx - hw - 30, mid_y, big, palette['stars'][0], 3.8, -0.6, 0.55, 1.0),
        (cx + hw + 30, mid_y, big, palette['stars'][1], 3.8, -2.5, 0.55, 1.0),
        (cx - hw - 47, mid_y - 11, small, palette['stars'][2], 4.7, -1.8, 0.38, 0.95),
        (cx + hw + 47, mid_y - 11, small, palette['stars'][3], 4.7, -3.6, 0.38, 0.95),
        (cx - hw - 49, mid_y + 9, small * 0.72, palette['stars'][4], 5.2, -3.0, 0.30, 0.80),
        (cx + hw + 49, mid_y + 9, small * 0.72, palette['stars'][5], 5.2, -0.2, 0.30, 0.80),
    ]
    star_svg = '\n'.join(
        f'  <path d="{star(x, y, r)}" fill="{col}">{twinkle(dur, begin, lo, hi)}</path>'
        for x, y, r, col, dur, begin, lo, hi in stars)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-label="{text}">\n'
        f'  <title>{text}</title>\n'
        f'  <style>\n    {font_face_css(font)}\n  </style>\n'
        f'  <defs>\n'
        f'    <clipPath id="reveal">\n'
        f'      <rect x="{left - 13:.2f}" y="0" width="{reveal_w:.2f}" height="{H}">\n'
        f'        <animate attributeName="width" values="0;{reveal_w:.2f}" '
        f'keyTimes="0;1" dur="{V["dur"]:.2f}s" begin="0s" fill="freeze" '
        f'calcMode="spline" keySplines="0.25 0.1 0.25 1" />\n'
        f'      </rect>\n'
        f'    </clipPath>\n'
        f'  </defs>\n'
        f'{star_svg}\n'
        f'  <g clip-path="url(#reveal)">\n'
        f'    <text x="{cx:.2f}" y="{baseline:.2f}" text-anchor="middle" '
        f'font-family="\'Cinzel\', Georgia, \'Times New Roman\', serif" font-weight="{WEIGHT}" '
        f'font-size="{fs:g}" letter-spacing="{ls:g}" fill="{palette[key]}">{text}</text>\n'
        f'  </g>\n'
        f'</svg>\n'
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chars = ''.join(sorted(set(''.join(V['text'] for V in HEADINGS.values()))))
    font = load_font('cinzel', WEIGHT, chars)
    for key, V in HEADINGS.items():
        for theme in ('dark', 'light'):
            svg = build(key, V, font, theme)
            path = OUT / f'{key}-{theme}.svg'
            path.write_text(svg)
            print(f'{path.name}: {V["W"]}x{V["H"]}, {len(svg.encode())} bytes')


if __name__ == '__main__':
    main()
