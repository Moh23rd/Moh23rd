#!/usr/bin/env python3
"""Adds a static fallback and accessible title to the Chainsaw Man headings.

assets/headings/moh23rd.svg and assets/headings/github-stats.svg were generated
by readme-typing-svg (https://github.com/DenverCoder1/readme-typing-svg). Their
<path id='path0'> has no default "d" attribute, so the words only appear while
SVG animation runs. This script gives the path its full-width line as the
default, so the words stay visible where animation does not run (such as the
GitHub mobile app), and adds role, aria-label and a <title>. It is safe to run
more than once.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADINGS = [
    ('moh23rd.svg', 'm0,38 h560', 'MOH23RD'),
    ('github-stats.svg', 'm0,36 h680', 'GITHUB STATS'),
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

    path = re.search(
        r"<path\b(?=[^>]*\bid=(['\"])path0\1)([^>]*)>",
        text,
        flags=re.S,
    )
    if not path:
        raise ValueError('no <path id=path0>')
    quote = path.group(1)
    attrs = path.group(2)
    if not re.search(r'\sd=', attrs):
        new_path = f'<path{attrs} d={quote}{path_d}{quote}>'
        text = text[:path.start()] + new_path + text[path.end():]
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
            print(f'{filename}: added static fallback and title')
        else:
            print(f'{filename}: already has static fallback and title')
    return 0


if __name__ == '__main__':
    sys.exit(main())
