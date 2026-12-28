#!/usr/bin/env python3
"""Builds the animated Chainsaw Man intro SVGs.

Five lines in three widths (wide, mid, narrow) and two themes (dark, light).
Each line types in from left to right. Word gaps use a small red blood-drop
shape between the words, plus one at the start of each line (no emojis, no
slashes). Share Tech Mono (SIL OFL) is embedded as base64 WOFF2. The clips are
fully open by default, so the intro stays visible where SVG animation does not
run (such as the GitHub mobile app) and the animation only closes it to type.
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'

LINES = [
    ['CSS', 'Flutter', 'JavaScript', 'Kotlin'],
    ['clean UI', 'smooth UX'],
    ['anime', 'games', 'soccer'],
    ['books', 'music', 'podcasts'],
    ['photography'],
]

# Width, font size and gap ratios for each screen class. Taller/narrower
# phones get a narrower canvas with a larger relative font, so the lines stay
# readable in the small GitHub mobile column.
VARIANTS = {
    '': {'W': 680, 'fs': 23.0, 'icon': 0.31, 'gap': 0.50, 'speed': 250.0},
    'mid': {'W': 580, 'fs': 21.5, 'icon': 0.31, 'gap': 0.50, 'speed': 250.0},
    'narrow': {'W': 390, 'fs': 18.5, 'icon': 0.28, 'gap': 0.35, 'speed': 235.0},
}
# Share Tech Mono advances 0.54 em per character. Every word gets an exact
# textLength, so the spacing around each drop stays the same in every browser.
CW_RATIO = 0.54
LINE_H_RATIO = 1.55
# Share Tech Mono metrics: cap height 0.70 em, descenders 0.17 em below the
# baseline. The same padding above the caps and below the descenders keeps the
# block centred in the canvas.
CAP_RATIO = 0.70
DESC_RATIO = 0.17
PAD_RATIO = 0.40
START = 0.25
MIN_DUR = 0.62
PAUSE = 0.34

FONT_CHARS = ''.join(sorted({ch for line in LINES for word in line for ch in word}))


def load_font_b64():
    """Download Share Tech Mono (latin) and subset it to the glyphs used here."""
    import re
    import sys
    import tempfile
    import urllib.request
    from fontTools.subset import main as subset_main

    tmp = Path(tempfile.gettempdir())
    out = tmp / 'moh-sharetech.woff2'
    if not out.exists():
        css_url = 'https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap'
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
        full = tmp / 'moh-sharetech-full.woff2'
        full.write_bytes(urllib.request.urlopen(font_url, timeout=30).read())
        chars = tmp / 'moh-sharetech-chars.txt'
        chars.write_text(FONT_CHARS)
        old = sys.argv[:]
        sys.argv = [
            'pyftsubset', str(full), f'--text-file={chars}', '--flavor=woff2',
            f'--output-file={out}', '--no-hinting', '--desubroutinize',
        ]
        subset_main()
        sys.argv = old
    return base64.b64encode(out.read_bytes()).decode('ascii')


FONT_B64 = load_font_b64()


def drop(cx, cy, fs):
    """Small red blood-drop shape centred near (cx, cy)."""
    s = fs / 20.0
    r = 3.1 * s
    top = cy - 4.3 * s
    c = 1.9 * s
    return (
        f'M{cx:.2f},{top:.2f} '
        f'C{cx + c:.2f},{cy - c:.2f} {cx + r:.2f},{cy - 0.2 * s:.2f} {cx + r:.2f},{cy + 1.5 * s:.2f} '
        f'A{r:.2f},{r:.2f} 0 1 1 {cx - r:.2f},{cy + 1.5 * s:.2f} '
        f'C{cx - r:.2f},{cy - 0.2 * s:.2f} {cx - c:.2f},{cy - c:.2f} {cx:.2f},{top:.2f} Z'
    )


def layout_line(words, V):
    """Returns (line_width, items) for one line inside a variant."""
    W = V['W']
    fs = V['fs']
    cw = CW_RATIO * fs
    icon_w = V['icon'] * fs
    gap = V['gap'] * fs
    sep = gap + icon_w + gap
    width = icon_w + gap + sum(len(w) * cw for w in words) + (len(words) - 1) * sep
    items = []
    x = (W - width) / 2
    items.append(('drop', x + icon_w / 2))
    x += icon_w + gap
    for i, word in enumerate(words):
        items.append(('word', x, word))
        x += len(word) * cw
        if i < len(words) - 1:
            items.append(('drop', x + gap + icon_w / 2))
            x += sep
    return width, items


def build(V, text_color, icon_color):
    W = V['W']
    fs = V['fs']
    cw = CW_RATIO * fs
    line_h = LINE_H_RATIO * fs
    base_y = (PAD_RATIO + CAP_RATIO) * fs
    H = int(round(base_y + (len(LINES) - 1) * line_h + (DESC_RATIO + PAD_RATIO) * fs))
    clip_y_pad = 1.05 * fs
    clip_h = 1.60 * fs
    drop_y_off = 0.30 * fs

    lines_svg = []
    defs = []
    plans = []
    t = START
    for words in LINES:
        width, items = layout_line(words, V)
        dur = max(MIN_DUR, round(width / V['speed'], 2))
        plans.append((width, items, t, dur))
        t += dur + PAUSE
    end = t
    total = round(end + 0.4, 2)
    for i, (width, items, start, dur) in enumerate(plans):
        baseline = base_y + i * line_h
        clip_y = baseline - clip_y_pad
        defs.append(
            f'    <clipPath id="c{i}">\n'
            f'      <rect x="{(W - width) / 2:.2f}" y="{clip_y:.2f}" width="{width:.2f}" height="{clip_h:.2f}">\n'
            f'        <animate attributeName="width" values="0;0;{width:.2f};{width:.2f}" '
            f'keyTimes="0;{start / total:.5f};{(start + dur) / total:.5f};1" '
            f'dur="{total:.2f}s" begin="0s" fill="freeze" calcMode="linear" />\n'
            f'      </rect>\n'
            f'    </clipPath>'
        )
        parts = [f'  <g clip-path="url(#c{i})">']
        for item in items:
            if item[0] == 'drop':
                cx = item[1]
                cy = baseline - drop_y_off
                parts.append(f'    <path d="{drop(cx, cy, fs)}" fill="{icon_color}" />')
            else:
                _, x, word = item
                parts.append(
                    f'    <text x="{x:.2f}" y="{baseline:.2f}" font-family="\'Share Tech Mono\', monospace" '
                    f'font-size="{fs:g}" fill="{text_color}" xml:space="preserve" '
                    f'textLength="{len(word) * cw:.2f}" lengthAdjust="spacing">{word}</text>'
                )
        parts.append('  </g>')
        lines_svg.append('\n'.join(parts))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        'aria-label="About Moh23rd: CSS, Flutter, JavaScript and Kotlin; clean UI and smooth UX; '
        'anime, games and soccer; books, music and podcasts; photography">\n'
        '  <title>About Moh23rd</title>\n'
        '  <style>\n'
        '    @font-face {\n'
        '      font-family: \'Share Tech Mono\';\n'
        '      font-style: normal;\n'
        '      font-weight: 400;\n'
        '      src: url(data:font/woff2;base64,' + FONT_B64 + ') format(\'woff2\');\n'
        '    }\n'
        '  </style>\n'
        '  <defs>\n' + '\n'.join(defs) + '\n  </defs>\n' + '\n'.join(lines_svg) + '\n</svg>\n'
    ), end, H


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for key, V in VARIANTS.items():
        suffix = f'-{key or "wide"}'
        dark, end_dark, H = build(V, '#F2E9E4', '#FF3B30')
        light, end_light, _ = build(V, '#7A0F18', '#E11D2E')
        (ASSETS / f'intro-dark{suffix}.svg').write_text(dark)
        (ASSETS / f'intro-light{suffix}.svg').write_text(light)
        print(f'intro{suffix}: {V["W"]}x{H}, ends {end_dark:.2f}s, {len(dark.encode())} bytes')
    for words in LINES:
        w, _ = layout_line(words, VARIANTS[''])
        print(f'  wide line {w:.1f}px:', ' / '.join(words))


if __name__ == '__main__':
    main()
