#!/usr/bin/env python3
"""Builds the animated Frieren quote SVGs.

Ten official quotes cycle in place: each quote types in from left to right,
holds for a few seconds, fades out, and passes to the next. Three widths (wide,
mid, narrow) and two themes (dark, light). Long quotes wrap into balanced lines
so nothing gets clipped on a phone. EB Garamond Italic (SIL OFL) is used for
the quote and Cinzel Bold for the gold attribution; both are embedded as small
base64 WOFF2 subsets that hold exactly the glyphs used here.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frieren_fontkit import load_font, font_face_css, text_width  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren'

QUOTES = [
    ('We only traveled together for a mere ten years.', 'Frieren'),
    ('Why didn’t I try to get to know him better?', 'Frieren'),
    ('It’s what Himmel the Hero would have done.', 'Heiter'),
    ('To live is to be known and remembered by others.', 'Himmel'),
    ('And you were always there in those beautiful memories.', 'Himmel'),
    ('Because of you, I had this delightful adventure at the very end.', 'Himmel'),
    ('Magic is the most fun when you’re searching for it.', 'Frieren'),
    ('It’s not just children who need emotional support.', 'Himmel'),
    ('Thoughts have to be put into words for them to get across.', 'Sein'),
    ('I’m glad I was able to go on an adventure with you all.', 'Frieren'),
]

QUOTE_WEIGHT = 500
ATTR_WEIGHT = 700
QUOTE_FAMILY = 'EB Garamond'
ATTR_FAMILY = 'Cinzel'

TOTAL_CYCLE = 70.0  # 10 quotes, 7.0 s each
SLOT = TOTAL_CYCLE / len(QUOTES)
FADE = 0.45
START_TYPE = 0.14
WRAP_SAFETY = 1.055
CLIP_SAFETY = 1.085
CLIP_PAD = 16.0

VARIANTS = {
    '': {'W': 860, 'fs': 29.5, 'lh': 1.30, 'attr_fs': 17.5, 'tracking': 1.6,
         'pad_x': 26.0, 'pad_top': 0.36, 'attr_gap': 0.96, 'pad_bottom': 0.42},
    'mid': {'W': 560, 'fs': 26.5, 'lh': 1.30, 'attr_fs': 15.5, 'tracking': 1.4,
            'pad_x': 18.0, 'pad_top': 0.38, 'attr_gap': 0.96, 'pad_bottom': 0.42},
    'narrow': {'W': 340, 'fs': 22.0, 'lh': 1.28, 'attr_fs': 13.0, 'tracking': 1.2,
               'pad_x': 10.0, 'pad_top': 0.44, 'attr_gap': 1.06, 'pad_bottom': 0.44},
}

THEMES = {
    'dark': {'quote': '#E9F0FB', 'attr': '#F4D084'},
    'light': {'quote': '#1E2E52', 'attr': '#9B6A1E'},
}

QUOTE_CHARS = ''.join(sorted(set(
    ''.join(q for q, _ in QUOTES) + ' — ' + ''.join(who for _, who in QUOTES))))
ATTR_CHARS = ''.join(sorted(set('— ' + ''.join(who for _, who in QUOTES))))


def esc(text):
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def wrap_balanced(text, max_w, fs, font):
    """Split words into balanced lines that each fit inside max_w."""
    words = text.split(' ')
    if text_width(text, fs, font) <= max_w:
        return [text]
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def solve(start):
        if start == len(words):
            return (0, 0.0, ())
        best = None
        width = 0.0
        for end in range(start, len(words)):
            piece = ' '.join(words[start:end + 1])
            width = text_width(piece, fs, font)
            if width > max_w:
                break
            sub = solve(end + 1)
            if sub is None:
                continue
            cand = (sub[0] + 1, max(width, sub[1]), (end + 1,) + sub[2])
            if best is None or (cand[0], cand[1]) < (best[0], best[1]):
                best = cand
        return best

    result = solve(0)
    if result is None:
        return [text]
    lines = []
    start = 0
    for end in result[2]:
        lines.append(' '.join(words[start:end]))
        start = end
    return lines


def clip_anim(clip_w, keys):
    kt = ';'.join(f'{k:.5f}' for k, _ in keys)
    vals = ';'.join(v for _, v in keys)
    return (
        f'          <animate attributeName="width" values="{vals}" keyTimes="{kt}" '
        f'dur="{TOTAL_CYCLE:g}s" begin="0s" repeatCount="indefinite" calcMode="linear" />'
    )


def build(V, theme, qfont, afont):
    colors = THEMES[theme]
    W = V['W']
    fs = V['fs']
    lh = V['lh'] * fs
    afs = V['attr_fs']
    tracking = V['tracking']
    max_w = (W - 2 * V['pad_x']) / WRAP_SAFETY
    wrapped = [wrap_balanced(q, max_w, fs, qfont) for q, _ in QUOTES]
    max_lines = max(len(lines) for lines in wrapped)

    qmax = max(qfont['glyph_y'][ch][1] for ch in QUOTE_CHARS if ch.strip())
    qmin = min(qfont['glyph_y'][ch][0] for ch in QUOTE_CHARS if ch.strip())
    first_base = (V['pad_top'] + qmax) * fs
    last_base = first_base + (max_lines - 1) * lh
    attr_base = last_base + V['attr_gap'] * fs
    H = int(round(attr_base + V['pad_bottom'] * fs))

    defs = []
    groups = []
    for qi, (quote, who) in enumerate(QUOTES):
        lines = wrapped[qi]
        start = qi * SLOT
        end = start + SLOT
        fade_in = 0.05 if qi == 0 else FADE
        kt = [0.0, start / TOTAL_CYCLE, (start + fade_in) / TOTAL_CYCLE,
              (end - FADE) / TOTAL_CYCLE, end / TOTAL_CYCLE, 1.0]
        kt = [min(1.0, max(0.0, k)) for k in kt]
        for k in range(1, len(kt)):
            if kt[k] <= kt[k - 1]:
                kt[k] = min(1.0, kt[k - 1] + 0.0001)
        # The first quote is visible by default, so it still shows where SVG
        # animation does not run; the animation fades it and cycles the rest.
        parts = [
            f'    <g opacity="{1 if qi == 0 else 0}">',
            f'      <animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="{";".join(f"{k:.5f}" for k in kt)}" dur="{TOTAL_CYCLE:g}s" '
            f'begin="0s" repeatCount="indefinite" calcMode="linear" />',
        ]
        type_total = max(0.95, min(2.45, 0.48 + len(quote) * 0.03))
        weights = [max(1, len(line)) for line in lines]
        total_w = sum(weights)
        cursor_t = start + START_TYPE
        for li, line in enumerate(lines):
            raw_w = text_width(line, fs, qfont)
            clip_w = raw_w * CLIP_SAFETY + 2 * CLIP_PAD
            clip_x = W / 2 - clip_w / 2
            baseline = first_base + li * lh
            line_dur = max(0.16, type_total * weights[li] / total_w)
            type_end = cursor_t + line_dur
            defs.append(
                f'      <clipPath id="q{qi}-{li}">\n'
                f'        <rect x="{clip_x:.2f}" y="{baseline - (qmax + 0.10) * fs:.2f}" width="{clip_w:.2f}" '
                f'height="{(qmax - qmin + 0.26) * fs:.2f}">\n'
                + clip_anim(clip_w, [(0, '0'), (cursor_t / TOTAL_CYCLE, '0'),
                                     (type_end / TOTAL_CYCLE, f'{clip_w:.2f}'),
                                     (end / TOTAL_CYCLE, f'{clip_w:.2f}'), (1, '0')])
                + '\n        </rect>\n      </clipPath>'
            )
            parts.append(
                f'      <g clip-path="url(#q{qi}-{li})">\n'
                f'        <text x="{W / 2:.2f}" y="{baseline:.2f}" text-anchor="middle" '
                f'font-family="\'EB Garamond\', Georgia, \'Times New Roman\', serif" '
                f'font-style="italic" font-weight="{QUOTE_WEIGHT}" font-size="{fs:g}" '
                f'fill="{colors["quote"]}" xml:space="preserve">{esc(line)}</text>\n'
                f'      </g>'
            )
            cursor_t = type_end + 0.02

        attr = f'— {who}'
        raw_attr_w = text_width(attr, afs, afont, tracking=tracking)
        attr_clip_w = raw_attr_w * 1.07 + 2 * CLIP_PAD
        attr_clip_x = W / 2 - attr_clip_w / 2
        attr_start = min(cursor_t, start + 2.7)
        attr_dur = 0.50
        defs.append(
            f'      <clipPath id="q{qi}-a">\n'
            f'        <rect x="{attr_clip_x:.2f}" y="{attr_base - (afont["cap"] + 0.16) * afs:.2f}" '
            f'width="{attr_clip_w:.2f}" height="{(afont["cap"] + 0.32) * afs:.2f}">\n'
            + clip_anim(attr_clip_w, [(0, '0'), (attr_start / TOTAL_CYCLE, '0'),
                                      ((attr_start + attr_dur) / TOTAL_CYCLE, f'{attr_clip_w:.2f}'),
                                      (end / TOTAL_CYCLE, f'{attr_clip_w:.2f}'), (1, '0')])
            + '\n        </rect>\n      </clipPath>'
        )
        parts.append(
            f'      <g clip-path="url(#q{qi}-a)">\n'
            f'        <text x="{W / 2:.2f}" y="{attr_base:.2f}" text-anchor="middle" '
            f'font-family="\'Cinzel\', Georgia, \'Times New Roman\', serif" '
            f'font-weight="{ATTR_WEIGHT}" font-size="{afs:g}" letter-spacing="{tracking:g}" '
            f'fill="{colors["attr"]}" xml:space="preserve">{esc(attr)}</text>\n'
            f'      </g>'
        )
        parts.append('    </g>')
        groups.append('\n'.join(parts))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-label="Quotes from Frieren: Beyond Journey\'s End">\n'
        '  <title>Quotes from Frieren: Beyond Journey\'s End</title>\n'
        f'  <style>\n    {font_face_css(qfont)}\n    {font_face_css(afont)}\n  </style>\n'
        f'  <defs>\n' + '\n'.join(defs) + '\n  </defs>\n'
        + '\n'.join(groups) + '\n</svg>\n'
    ), H, max_lines, wrapped


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    qfont = load_font('ebgaramond', QUOTE_WEIGHT, QUOTE_CHARS, italic=True, kern=True)
    afont = load_font('cinzel', ATTR_WEIGHT, ATTR_CHARS, kern=True)
    for key, V in VARIANTS.items():
        suffix = f'-{key or "wide"}'
        for theme in ('dark', 'light'):
            svg, H, max_lines, wrapped = build(V, theme, qfont, afont)
            (OUT / f'quote-{theme}{suffix}.svg').write_text(svg)
        print(f'quote{suffix}: {V["W"]}x{H}, max {max_lines} lines, {len(svg.encode())} bytes')
        if key in ('', 'narrow'):
            for q, who in QUOTES:
                pass
            longest = max(wrapped, key=len)
            print('   widest wrap:', ' / '.join(longest))


if __name__ == '__main__':
    main()
