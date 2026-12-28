#!/usr/bin/env python3
"""Builds the animated Frieren intro SVGs.

Five lines in three widths (wide, mid, narrow) and two themes (dark, light).
The text is kept compact so this block takes little space under the MOH23RD
heading. Each line types in from left to right. A gold four-point star opens
every line and small four-point stars in a mix of bright solid colours (azure,
rose, mint, violet, amber) separate the words (no emojis, no slashes).
EB Garamond SemiBold (SIL OFL) is embedded as a small base64 WOFF2 subset.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frieren_fontkit import load_font, font_face_css, text_width  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren'

LINES = [
    ['CSS', 'Flutter', 'JavaScript', 'Kotlin'],
    ['clean UI', 'smooth UX'],
    ['anime', 'games', 'soccer'],
    ['books', 'music', 'podcasts'],
    ['photography'],
]

WEIGHT = 600
VARIANTS = {
    '': {'W': 680, 'fs': 28.5, 'lead': 0.35, 'sep': 0.245, 'gap': 0.33,
         'lh': 1.36, 'pad': 50, 'speed': 285.0},
    'mid': {'W': 580, 'fs': 25.5, 'lead': 0.34, 'sep': 0.24, 'gap': 0.32,
            'lh': 1.36, 'pad': 36, 'speed': 260.0},
    'narrow': {'W': 390, 'fs': 20.5, 'lead': 0.31, 'sep': 0.215, 'gap': 0.28,
               'lh': 1.36, 'pad': 18, 'speed': 220.0},
}
TOP_PAD = 0.38
BOTTOM_PAD = 0.36
START = 0.25
MIN_DUR = 0.55
PAUSE = 0.30

THEMES = {
    'dark': {'text': '#E9F0FB', 'lead': '#F4D084',
             'seps': ['#7FB4FF', '#F7A6C4', '#8AE3CC', '#C4B2FF', '#F7C873']},
    'light': {'text': '#1E2E52', 'lead': '#A5762A',
              'seps': ['#3568C9', '#C95288', '#1F9B86', '#7A63D9', '#B07C20']},
}

FONT_CHARS = ''.join(sorted({ch for line in LINES for word in line for ch in word}))


def star(cx, cy, r, pinch=0.20):
    k = r * pinch
    return (
        f'M{cx:.2f},{cy - r:.2f} '
        f'Q{cx + k:.2f},{cy - k:.2f} {cx + r:.2f},{cy:.2f} '
        f'Q{cx + k:.2f},{cy + k:.2f} {cx:.2f},{cy + r:.2f} '
        f'Q{cx - k:.2f},{cy + k:.2f} {cx - r:.2f},{cy:.2f} '
        f'Q{cx - k:.2f},{cy - k:.2f} {cx:.2f},{cy - r:.2f} Z'
    )


def fit_fs(V, font):
    """Shrink the font size a little if the longest line would not fit."""
    fs = V['fs']
    for _ in range(8):
        widest = max(layout_line(words, V, fs, font)[0] for words in LINES)
        limit = V['W'] - 2 * V['pad']
        if widest <= limit:
            return fs
        fs *= limit / widest
    return fs


def layout_line(words, V, fs, font):
    W = V['W']
    lead_r = V['lead'] * fs
    sep_r = V['sep'] * fs
    gap = V['gap'] * fs
    word_ws = [text_width(w, fs, font) for w in words]
    width = (2 * lead_r + gap + sum(word_ws)
             + (len(words) - 1) * (2 * gap + 2 * sep_r))
    items = []
    x = (W - width) / 2
    items.append(('star', x + lead_r, lead_r, 'lead'))
    x += 2 * lead_r + gap
    for i, word in enumerate(words):
        items.append(('word', x, word, word_ws[i]))
        x += word_ws[i]
        if i < len(words) - 1:
            x += gap
            items.append(('star', x + sep_r, sep_r, 'sep'))
            x += 2 * sep_r + gap
    return width, items


def build(V, theme, font):
    colors = THEMES[theme]
    W = V['W']
    fs = fit_fs(V, font)
    ymax = max(font['glyph_y'][ch][1] for ch in FONT_CHARS if ch.strip())
    ymin = min(font['glyph_y'][ch][0] for ch in FONT_CHARS if ch.strip())
    line_h = V['lh'] * fs
    first_base = (TOP_PAD + ymax) * fs
    H = int(round(first_base + (len(LINES) - 1) * line_h
                  + (-ymin + BOTTOM_PAD) * fs))
    clip_pad = 4.0

    # Lay out every line first so the reveal can be one timed animation whose
    # clips are fully open by default. Where SVG animation does not run, the
    # whole intro simply stays visible; the animation only closes it to type.
    plans = []
    t = START
    for words in LINES:
        width, items = layout_line(words, V, fs, font)
        dur = max(MIN_DUR, round(width / V['speed'], 2))
        plans.append((words, width, items, t, dur))
        t += dur + PAUSE
    end = t
    total = round(end + 0.4, 2)
    defs = []
    groups = []
    sep_i = 0
    for i, (words, width, items, start, dur) in enumerate(plans):
        baseline = first_base + i * line_h
        left = (W - width) / 2
        clip_y = baseline - ymax * fs - clip_pad
        clip_h = (ymax - ymin) * fs + 2 * clip_pad
        full = width + clip_pad
        defs.append(
            f'    <clipPath id="c{i}">\n'
            f'      <rect x="{left - clip_pad / 2:.2f}" y="{clip_y:.2f}" width="{full:.2f}" height="{clip_h:.2f}">\n'
            f'        <animate attributeName="width" values="0;0;{full:.2f};{full:.2f}" '
            f'keyTimes="0;{start / total:.5f};{(start + dur) / total:.5f};1" '
            f'dur="{total:.2f}s" begin="0s" fill="freeze" calcMode="linear" />\n'
            f'      </rect>\n'
            f'    </clipPath>'
        )
        parts = [f'  <g clip-path="url(#c{i})">']
        for kind, x, *rest in items:
            if kind == 'star':
                r, role = rest
                cx = x
                cy = baseline - 0.30 * fs
                if role == 'lead':
                    col = colors['lead']
                else:
                    col = colors['seps'][sep_i % len(colors['seps'])]
                    sep_i += 1
                parts.append(
                    f'    <path d="{star(cx, cy, r)}" fill="{col}" />')
            else:
                word, wwidth = rest
                parts.append(
                    f'    <text x="{x:.2f}" y="{baseline:.2f}" '
                    f'font-family="\'EB Garamond\', Georgia, \'Times New Roman\', serif" '
                    f'font-weight="{WEIGHT}" font-size="{fs:.2f}" fill="{colors["text"]}" '
                    f'xml:space="preserve" textLength="{wwidth:.2f}" '
                    f'lengthAdjust="spacing">{word}</text>')
        parts.append('  </g>')
        groups.append('\n'.join(parts))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" '
        'aria-label="About Moh23rd: CSS, Flutter, JavaScript and Kotlin; clean UI and smooth UX; '
        'anime, games and soccer; books, music and podcasts; photography">\n'
        '  <title>About Moh23rd</title>\n'
        f'  <style>\n    {font_face_css(font)}\n  </style>\n'
        f'  <defs>\n' + '\n'.join(defs) + '\n  </defs>\n'
        + '\n'.join(groups) + '\n</svg>\n'
    ), end, H, fs


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    font = load_font('ebgaramond', WEIGHT, FONT_CHARS)
    for key, V in VARIANTS.items():
        suffix = f'-{key or "wide"}'
        end = 0.0
        for theme in ('dark', 'light'):
            svg, end, H, fs = build(V, theme, font)
            (OUT / f'intro-{theme}{suffix}.svg').write_text(svg)
        print(f'intro{suffix}: {V["W"]}x{H}, fs {fs:.2f}, ends {end:.2f}s, {len(svg.encode())} bytes')


if __name__ == '__main__':
    main()
