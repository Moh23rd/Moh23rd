#!/usr/bin/env python3
"""Builds the animated Chainsaw Man quote SVGs.

Ten short quotes cycle in place: each quote types in from left to right, holds
for a few seconds, fades out, and passes to the next. Three widths (wide, mid,
narrow) and two themes (dark, light). Long quotes wrap into balanced lines so
nothing gets clipped on a phone. EB Garamond Medium (SIL OFL) is embedded as a
small base64 WOFF2 subset that holds exactly the glyphs used here. Clips and
opacity default to the finished state for the first quote, so a quote stays
visible where SVG animation does not run (such as the GitHub mobile app).
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'
# Width metrics of the embedded subset, keyed by character (font units, 1000/em).
ADVANCE = {
    ' ': 213, '!': 264, ',': 236, '.': 236, '?': 383,
    'A': 702, 'B': 601, 'D': 758, 'E': 568, 'H': 807, 'I': 348, 'M': 907,
    'P': 571, 'Q': 762, 'T': 679, 'W': 953, 'Y': 605,
    'a': 413, 'b': 525, 'c': 408, 'd': 523, 'e': 400, 'f': 333, 'g': 458,
    'h': 531, 'i': 263, 'j': 240, 'k': 496, 'l': 256, 'm': 788, 'n': 541,
    'o': 498, 'p': 530, 'r': 362, 's': 336, 't': 335, 'u': 535,
    'v': 454, 'w': 709, 'x': 456, 'y': 453,
    '—': 953, '’': 241, '“': 426, '”': 426,
}

QUOTES = [
    ('I like the people who like me.', 'Denji'),
    ('Doesn’t anyone want Denji’s heart?', 'Denji'),
    ('I’m willing to die to keep living like this.', 'Denji'),
    ('If dreams do come true, I wanna hug a girl before I die.', 'Denji'),
    ('This is a contract. I’ll give you my heart, so show me your dreams.', 'Pochita'),
    ('You can either die as a devil or be kept by me as a human.', 'Makima'),
    ('All devils are born with a name.', 'Makima'),
    ('Bow before me, human! My name is Power!', 'Power'),
    ('Enemies are enemies. We’re only using them.', 'Aki Hayakawa'),
    ('The secret to a happy life is to stay ignorant and foolish.', 'Quanxi'),
]
TOTAL_CYCLE = 70.0  # 10 quotes, 7.0 s each
SLOT = TOTAL_CYCLE / len(QUOTES)
FADE = 0.45
START_TYPE = 0.14
END_HOLD = 0.30  # fade starts this long before the slot ends
# Safety margins: browser glyph rounding can make text about 3% wider than
# the raw font metrics, so wrap a little early and give each reveal clip
# generous side padding.
WRAP_SAFETY = 1.035
CENTER_SAFETY = 1.015
CLIP_SAFETY = 1.05
CLIP_PAD = 14.0

VARIANTS = {
    '': {
        'W': 860, 'fs': 26.0, 'lh': 32.0, 'attr_fs': 21.0, 'attr_lh': 27.0,
        'pad_x': 20.0, 'pad_top': 5.0, 'pad_bottom': 23.0, 'attr_gap': 26.0,
    },
    'mid': {
        'W': 560, 'fs': 24.0, 'lh': 30.0, 'attr_fs': 19.5, 'attr_lh': 25.0,
        'pad_x': 20.0, 'pad_top': 6.0, 'pad_bottom': 22.0, 'attr_gap': 24.0,
    },
    'narrow': {
        'W': 340, 'fs': 20.0, 'lh': 25.0, 'attr_fs': 16.5, 'attr_lh': 21.0,
        'pad_x': 14.0, 'pad_top': 8.0, 'pad_bottom': 20.5, 'attr_gap': 20.0,
    },
}

FONT_CHARS = ''.join(sorted(set(
    ''.join(quote for quote, _ in QUOTES) + ' — ' + ''.join(who for _, who in QUOTES)
)))


def load_font_b64():
    """Download EB Garamond Medium (latin) and subset it to the quote glyphs."""
    import re
    import sys
    import tempfile
    import urllib.request
    from fontTools.subset import main as subset_main

    tmp = Path(tempfile.gettempdir())
    out = tmp / 'moh-ebgaramond-quotes.woff2'
    if not out.exists():
        css_url = 'https://fonts.googleapis.com/css2?family=EB+Garamond:wght@500&display=swap'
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
        full = tmp / 'moh-ebgaramond-full.woff2'
        full.write_bytes(urllib.request.urlopen(font_url, timeout=30).read())
        chars = tmp / 'moh-ebgaramond-chars.txt'
        chars.write_text(FONT_CHARS)
        old = sys.argv[:]
        sys.argv = [
            'pyftsubset', str(full), f'--text-file={chars}', '--flavor=woff2',
            f'--output-file={out}', '--layout-features=kern', '--no-hinting',
            '--desubroutinize',
        ]
        subset_main()
        sys.argv = old
    return base64.b64encode(out.read_bytes()).decode('ascii')


FONT_B64 = load_font_b64()


def text_width(text, fs):
    return sum(ADVANCE.get(ch, 450) for ch in text) / 1000.0 * fs


def wrap_balanced(text, max_w, fs):
    """Split words into balanced lines that each fit inside max_w."""
    words = text.split(' ')
    if text_width(text, fs) <= max_w:
        return [text]
    space = text_width(' ', fs)
    n = len(words)

    from functools import lru_cache

    @lru_cache(maxsize=None)
    def solve(start):
        if start == n:
            return (0, 0.0, ())
        best = None
        width = 0.0
        for end in range(start, n):
            width += text_width(words[end], fs) + (space if end > start else 0.0)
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


def esc(text):
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def build(V, text_color, accent_color):
    W = V['W']
    fs = V['fs']
    max_w = W - 2 * V['pad_x']
    wrapped = [wrap_balanced(q, max_w / WRAP_SAFETY, fs) for q, _ in QUOTES]
    max_lines = max(len(lines) for lines in wrapped)
    first_base = V['pad_top'] + fs * 0.82
    last_quote_base = first_base + (max_lines - 1) * V['lh']
    attr_base = last_quote_base + V['attr_gap']
    H = int(round(attr_base + V['pad_bottom']))
    space = text_width(' ', fs)

    defs = []
    groups = []
    for qi, (quote, who) in enumerate(QUOTES):
        lines = wrapped[qi]
        start = qi * SLOT
        end = start + SLOT
        fade_in = 0.05 if qi == 0 else FADE
        kt = [
            0.0,
            start / TOTAL_CYCLE,
            (start + fade_in) / TOTAL_CYCLE,
            (end - FADE) / TOTAL_CYCLE,
            end / TOTAL_CYCLE,
            1.0,
        ]
        kt = [min(1.0, max(0.0, k)) for k in kt]
        # Keep key times strictly increasing.
        for k in range(1, len(kt)):
            if kt[k] <= kt[k - 1]:
                kt[k] = min(1.0, kt[k - 1] + 0.0001)
        opacity_anim = (
            f'      <animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="{";".join(f"{k:.5f}" for k in kt)}" dur="{TOTAL_CYCLE:g}s" '
            f'begin="0s" repeatCount="indefinite" calcMode="linear" />'
        )
        # Type time scales with the quote length, within a pleasant range.
        type_total = max(0.95, min(2.35, 0.45 + len(quote) * 0.028))
        weights = [max(1, len(line)) for line in lines]
        total_w = sum(weights)
        # The first quote is visible by default; later quotes start hidden and
        # are shown only by the animation.
        parts = [f'    <g class="q" opacity="{1 if qi == 0 else 0}">', opacity_anim]
        defs.append(f'    <g id="ql{qi}">')
        cursor_t = start + START_TYPE
        for li, line in enumerate(lines):
            raw_w = text_width(line, fs)
            width = raw_w * CENTER_SAFETY
            x = (W - width) / 2
            clip_w = raw_w * CLIP_SAFETY + 2 * CLIP_PAD
            baseline = first_base + li * V['lh']
            line_dur = max(0.16, type_total * weights[li] / total_w)
            type_end = cursor_t + line_dur
            defs.append(
                f'      <clipPath id="q{qi}-{li}">\n'
                f'        <rect x="{x - CLIP_PAD:.2f}" y="{baseline - fs * 1.02:.2f}" width="{clip_w:.2f}" height="{fs * 1.32:.2f}">\n'
                f'          <animate attributeName="width" values="0;0;{clip_w:.2f};{clip_w:.2f};0" '
                f'keyTimes="0;{cursor_t / TOTAL_CYCLE:.5f};{type_end / TOTAL_CYCLE:.5f};'
                f'{end / TOTAL_CYCLE:.5f};1" dur="{TOTAL_CYCLE:g}s" begin="0s" '
                f'repeatCount="indefinite" calcMode="linear" />\n'
                f'        </rect>\n'
                f'      </clipPath>'
            )
            parts.append(
                f'      <g clip-path="url(#q{qi}-{li})">\n'
                f'        <text x="{x:.2f}" y="{baseline:.2f}" font-family="\'EB Garamond\', Georgia, serif" '
                f'font-size="{fs:g}" fill="{text_color}" xml:space="preserve">{esc(line)}</text>\n'
                f'      </g>'
            )
            cursor_t = type_end + 0.02
        # Attribution line, centred under the quote.
        attr = f'— {who}'
        raw_attr_w = text_width(attr, V['attr_fs'])
        attr_w = raw_attr_w * CENTER_SAFETY
        attr_clip_w = raw_attr_w * CLIP_SAFETY + 2 * CLIP_PAD
        attr_x = (W - attr_w) / 2
        attr_y = attr_base
        # Reveal the attribution just after the quote text finishes.
        attr_start = min(cursor_t, start + 2.6)
        attr_dur = 0.48
        defs.append(
            f'      <clipPath id="q{qi}-a">\n'
            f'        <rect x="{attr_x - CLIP_PAD:.2f}" y="{attr_y - V["attr_fs"] * 1.02:.2f}" width="{attr_clip_w:.2f}" height="{V["attr_fs"] * 1.36:.2f}">\n'
            f'          <animate attributeName="width" values="0;0;{attr_clip_w:.2f};{attr_clip_w:.2f};0" '
            f'keyTimes="0;{attr_start / TOTAL_CYCLE:.5f};{(attr_start + attr_dur) / TOTAL_CYCLE:.5f};'
            f'{end / TOTAL_CYCLE:.5f};1" dur="{TOTAL_CYCLE:g}s" begin="0s" '
            f'repeatCount="indefinite" calcMode="linear" />\n'
            f'        </rect>\n'
            f'      </clipPath>'
        )
        parts.append(
            f'      <g clip-path="url(#q{qi}-a)">\n'
            f'        <text x="{attr_x:.2f}" y="{attr_y:.2f}" font-family="\'EB Garamond\', Georgia, serif" '
            f'font-size="{V["attr_fs"]:g}" fill="{accent_color}" xml:space="preserve">{esc(attr)}</text>\n'
            f'      </g>'
        )
        parts.append('    </g>')
        defs.append('    </g>')
        groups.append('\n'.join(parts))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        'aria-label="Quotes from Chainsaw Man">\n'
        '  <title>Quotes from Chainsaw Man</title>\n'
        '  <style>\n'
        '    @font-face {\n'
        '      font-family: \'EB Garamond\';\n'
        '      font-style: normal;\n'
        '      font-weight: 500;\n'
        '      src: url(data:font/woff2;base64,' + FONT_B64 + ') format(\'woff2\');\n'
        '    }\n'
        '  </style>\n'
        '  <defs>\n' + '\n'.join(defs) + '\n  </defs>\n' + '\n'.join(groups) + '\n</svg>\n'
    ), H, max_lines


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for key, V in VARIANTS.items():
        suffix = f'-{key or "wide"}'
        dark, H, lines = build(V, '#F2E9E4', '#FF3B30')
        light, _, _ = build(V, '#7A0F18', '#E11D2E')
        (ASSETS / f'quote-dark{suffix}.svg').write_text(dark)
        (ASSETS / f'quote-light{suffix}.svg').write_text(light)
        print(f'quote{suffix}: {V["W"]}x{H}, max {lines} quote lines, {len(dark.encode())} bytes')
    for q, who in QUOTES:
        print(f'  {len(q)} chars — {who}')


if __name__ == '__main__':
    main()
