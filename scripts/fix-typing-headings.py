#!/usr/bin/env python3
"""Makes the Chainsaw Man headings visible without SVG animation and centres them.

assets/headings/moh23rd.svg and assets/headings/github-stats.svg were generated
by readme-typing-svg (https://github.com/DenverCoder1/readme-typing-svg). Their
<path id='path0'> has no default "d" attribute, so the words only appear while
SVG animation runs. This script:

- gives the path its full-width line as the default, so the words stay visible
  where animation does not run (such as the GitHub mobile app);
- puts the path on an explicit baseline for the middle of the canvas and drops
  dominant-baseline='middle', so the caps sit exactly in the centre in every
  SVG renderer (the old baseline put the word too high where that attribute is
  ignored);
- adds role, aria-label and a <title>.

It is safe to run more than once.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# filename, centred path line, visible label
HEADINGS = [
    # 50x / 44px Orbitron caps in a 560x50 viewBox offset 10 from the top:
    # middle y = 10 + 25 = 35, cap height = 0.72 * 44 = 31.68 -> baseline 50.84.
    ('moh23rd.svg', 'm0,50.84 h560', 'MOH23RD'),
    # 72px canvas: middle y = 36, cap height = 0.72 * 40 = 28.8 -> baseline 50.4.
    ('github-stats.svg', 'm0,50.4 h680', 'GITHUB STATS'),
]


def patch(text, path_d, label):
    svg = re.search(r'<svg\b[^>]*>', text, flags=re.S)
    if not svg:
        raise ValueError('no <svg> opening tag')
    if "<title>" not in text:
        closing = svg.end()
        text = text[:closing] + f'\n    <title>{label}</title>' + text[closing:]
        svg = re.search(r'<svg\b[^>]*>', text, flags=re.S)
    tag = svg.group(0)
    if 'role=' not in tag:
        new_tag = tag[:-1].rstrip() + f"\n    role='img' aria-label='{label}'>"
        text = text[:svg.start()] + new_tag + text[svg.end():]

    # Give path0 the full-width default line, replacing any older default.
    path = re.search(
        r"<path\b(?=[^>]*\bid=(['\"])path0\1)([^>]*)>",
        text,
        flags=re.S,
    )
    if not path:
        raise ValueError('no <path id=path0>')
    quote = path.group(1)
    attrs = re.sub(r"\s+\bd=(['\"])[^'\"]*\1", '', path.group(2))
    new_path = f'<path{attrs} d={quote}{path_d}{quote}>'
    text = text[:path.start()] + new_path + text[path.end():]

    # Keep the typing animation on the same centred baseline.
    animate = re.search(
        r"<animate\b(?=[^>]*\battributeName=(['\"])d\1)([^>]*)>",
        text,
        flags=re.S,
    )
    if not animate:
        raise ValueError('no d animation for path0')
    start_d = re.sub(r'\s+h[0-9.]+$', ' h0', path_d)
    values = f'{start_d} ; {path_d} ; {path_d} ; {path_d}'
    anim_quote = animate.group(1)
    anim_attrs = re.sub(
        r"\s+\bvalues=(['\"])[^'\"]*\1",
        f' values={anim_quote}{values}{anim_quote}',
        animate.group(2),
    )
    new_animate = f'<animate{anim_attrs}>'
    text = text[:animate.start()] + new_animate + text[animate.end():]

    # An explicit baseline makes dominant-baseline unnecessary and unreliable.
    text = re.sub(r"\s+dominant-baseline=(['\"])middle\1", '', text)
    return text


def main():
    for filename, path_d, label in HEADINGS:
        asset = ROOT / 'assets' / 'headings' / filename
        if not asset.exists():
            print(f'Missing heading: {asset.relative_to(ROOT)}', file=sys.stderr)
            return 1
        original = asset.read_text(encoding='utf-8')
        try:
            patched = patch(original, path_d, label)
        except ValueError as error:
            print(f'{filename}: {error}', file=sys.stderr)
            return 1
        if patched != original:
            asset.write_text(patched, encoding='utf-8')
            print(f'{filename}: centred baseline and static fallback updated')
        else:
            print(f'{filename}: already centred with static fallback and title')
    return 0


if __name__ == '__main__':
    sys.exit(main())
