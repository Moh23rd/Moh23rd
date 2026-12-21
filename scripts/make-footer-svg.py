#!/usr/bin/env python3
"""Builds the stylised MOH23RD footer with Gerbera daisies.

The wordmark uses Bagel Fat One (SIL OFL). White Gerbera daisies sit on the
left corners and red Gerbera daisies sit on the right corners. Three widths
(wide, mid, narrow) and two themes (dark, light). The flowers sway slowly.
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'

WORD = 'MOH23RD'

# W, H: canvas. fs: wordmark font size. R: daisy radius.
# corners: quad = four daisies (top-left, bottom-left white; top-right,
# bottom-right red). diag = two larger daisies on opposite corners.
VARIANTS = {
    '': {'W': 680, 'H': 190, 'fs': 104.0, 'R': 38.0, 'corners': 'quad'},
    'mid': {'W': 560, 'H': 166, 'fs': 86.0, 'R': 31.0, 'corners': 'quad'},
    'narrow': {'W': 340, 'H': 136, 'fs': 55.0, 'R': 26.0, 'corners': 'diag'},
}

def load_font():
    """Download Bagel Fat One (latin) and subset it to the wordmark glyphs."""
    import re
    import sys
    import tempfile
    import urllib.request
    from fontTools.subset import main as subset_main
    from fontTools.ttLib import TTFont

    tmp = Path(tempfile.gettempdir())
    out = tmp / 'moh-bagelfat.woff2'
    if not out.exists():
        css_url = 'https://fonts.googleapis.com/css2?family=Bagel+Fat+One&display=swap'
        req = urllib.request.Request(
            css_url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
            },
        )
        css = urllib.request.urlopen(req, timeout=30).read().decode()
        block = re.search(r'/\* latin \*/\s*@font-face\s*\{([^}]+)\}', css).group(1)
        font_url = re.search(r'url\((https://[^)]+)\)', block).group(1)
        full = tmp / 'moh-bagelfat-full.woff2'
        full.write_bytes(urllib.request.urlopen(font_url, timeout=30).read())
        chars = tmp / 'moh-bagelfat-chars.txt'
        chars.write_text(WORD)
        old = sys.argv[:]
        sys.argv = [
            'pyftsubset', str(full), f'--text-file={chars}', '--flavor=woff2',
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
    cap_ratio = cap_height / upm if cap_height else 0.726
    b64 = base64.b64encode(out.read_bytes()).decode('ascii')
    font.close()
    return b64, advance, cap_ratio


FONT_B64, ADVANCE, CAP_RATIO = load_font()
WORD_UNITS = sum(ADVANCE[c] for c in WORD)


def petal_path(length, half_width):
    """A long, rounded Gerbera petal pointing up from the origin."""
    l = length
    w = half_width
    return (
        f'M0,{-0.12 * l:.2f} '
        f'C{-0.58 * w:.2f},{-0.28 * l:.2f} {-0.92 * w:.2f},{-0.63 * l:.2f} {-0.66 * w:.2f},{-0.88 * l:.2f} '
        f'C{-0.42 * w:.2f},{-1.01 * l:.2f} {0.42 * w:.2f},{-1.01 * l:.2f} {0.66 * w:.2f},{-0.88 * l:.2f} '
        f'C{0.92 * w:.2f},{-0.63 * l:.2f} {0.58 * w:.2f},{-0.28 * l:.2f} 0,{-0.12 * l:.2f} Z'
    )


def flower_markup(kind, cx, cy, R, theme, sway_dur, sway_begin):
    """Returns an SVG group for one Gerbera daisy, centred at (cx, cy)."""
    if kind == 'white':
        outer = '#FFFFFF'
        inner = '#F2E9E4' if theme == 'light' else '#F7F0EC'
        edge = '#5A0D15'
        ring = '#E11D2E'
        core = '#0D0D0D'
        dot = '#F2E9E4'
    else:
        outer = '#FF3B30' if theme == 'dark' else '#E11D2E'
        inner = '#D21627'
        edge = '#4A0A0F'
        ring = '#F2E9E4'
        core = '#0D0D0D'
        dot = '#FF3B30'
    sw = max(0.7, R * 0.045)
    outer_n = 16
    inner_n = 12
    outer_len = R * 0.98
    outer_w = R * 0.22
    inner_len = R * 0.68
    inner_w = R * 0.19
    petals = []
    for i in range(outer_n):
        angle = i * 360.0 / outer_n
        petals.append(
            f'<path d="{petal_path(outer_len, outer_w)}" fill="{outer}" stroke="{edge}" '
            f'stroke-width="{sw:.2f}" stroke-linejoin="round" transform="rotate({angle:.2f})" />'
        )
    for i in range(inner_n):
        angle = (i + 0.5) * 360.0 / inner_n
        petals.append(
            f'<path d="{petal_path(inner_len, inner_w)}" fill="{inner}" stroke="{edge}" '
            f'stroke-width="{sw:.2f}" stroke-linejoin="round" transform="rotate({angle:.2f})" />'
        )
    center = (
        f'<circle r="{R * 0.31:.2f}" fill="{core}" stroke="{edge}" stroke-width="{sw:.2f}" />'
        f'<circle r="{R * 0.225:.2f}" fill="{ring}" />'
        f'<circle r="{R * 0.125:.2f}" fill="{dot}" />'
    )
    petals_svg = '\n        '.join(petals)
    return (
        f'    <g transform="translate({cx:.2f} {cy:.2f})">\n'
        f'      <g>\n'
        f'        <animateTransform attributeName="transform" type="rotate" '
        f'values="-2.2;2.2;-2.2" keyTimes="0;0.5;1" dur="{sway_dur:g}s" '
        f'begin="{sway_begin:g}s" repeatCount="indefinite" calcMode="spline" '
        f'keySplines="0.42 0 0.58 1;0.42 0 0.58 1" />\n'
        f'        {petals_svg}\n'
        f'        {center}\n'
        f'      </g>\n'
        f'    </g>'
    )


def build(V, theme):
    W, H, fs, R = V['W'], V['H'], V['fs'], V['R']
    adv_w = WORD_UNITS / 1000.0 * fs
    adv_left = (W - adv_w) / 2.0
    ink_left = adv_left + 0.032 * fs
    ink_right = adv_left + adv_w - 0.025 * fs
    shadow_x = round(fs * 0.06, 2)
    shadow_y = round(fs * 0.075, 2)
    cap = CAP_RATIO * fs
    baseline = H / 2.0 + cap / 2.0 - shadow_y / 2.0
    ink_top = baseline - cap

    if theme == 'dark':
        fill = '#F2E9E4'
        shade = '#E11D2E'
    else:
        fill = '#0D0D0D'
        shade = '#E11D2E'

    flowers = []
    if V['corners'] == 'quad':
        cx_left = ink_left - R * 0.08
        cx_right = ink_right + R * 0.08
        ty = ink_top - R * 0.16
        by = baseline + R * 0.16
        for kind, cx, cy, dur, begin in [
            ('white', cx_left, ty, 11.0, 0.0),
            ('white', cx_left, by, 11.0, -3.1),
            ('red', cx_right, ty, 11.0, -5.4),
            ('red', cx_right, by, 11.0, -8.2),
        ]:
            flowers.append(flower_markup(kind, cx, cy, R, theme, dur, begin))
    else:
        # Narrow screens: two larger daisies on opposite corners.
        flowers.append(flower_markup('white', ink_left - R * 0.05, ink_top - R * 0.10, R, theme, 11.0, 0.0))
        flowers.append(flower_markup('red', ink_right + R * 0.05, baseline + R * 0.10, R, theme, 11.0, -5.2))

    shadow = (
        f'    <text x="{W / 2.0:.2f}" y="{baseline + shadow_y:.2f}" text-anchor="middle" '
        f'font-family="\'Bagel Fat One\', sans-serif" font-size="{fs:g}" fill="{shade}" '
        f'letter-spacing="1">{WORD}</text>'
    )
    word = (
        f'    <text x="{W / 2.0:.2f}" y="{baseline:.2f}" text-anchor="middle" '
        f'font-family="\'Bagel Fat One\', sans-serif" font-size="{fs:g}" fill="{fill}" '
        f'letter-spacing="1">{WORD}</text>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        'aria-label="MOH23RD with white Gerbera daisies on the left corners and red Gerbera daisies on the right corners">\n'
        '  <style>\n'
        '    @font-face {\n'
        '      font-family: \'Bagel Fat One\';\n'
        '      font-style: normal;\n'
        '      font-weight: 400;\n'
        '      src: url(data:font/woff2;base64,' + FONT_B64 + ') format(\'woff2\');\n'
        '    }\n'
        '  </style>\n'
        '  <g>\n' + '\n'.join(flowers) + '\n  </g>\n' + shadow + '\n' + word + '\n</svg>\n'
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
