#!/usr/bin/env python3
"""Switches the active profile theme.

Copies the chosen theme's README.md and CREDITS.md from themes/<theme>/ to the
repository root and updates the active/saved labels in themes/README.md.

Usage: python3 scripts/switch-theme.py frieren|chainsaw-man
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

THEMES = {
    'frieren': "Frieren: Beyond Journey's End",
    'chainsaw-man': 'Chainsaw Man',
}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in THEMES:
        names = '|'.join(THEMES)
        print(f'Usage: python3 scripts/switch-theme.py {names}', file=sys.stderr)
        return 2

    key = sys.argv[1]
    label = THEMES[key]
    theme_dir = ROOT / 'themes' / key
    copies = [
        (theme_dir / 'README.md', ROOT / 'README.md'),
        (theme_dir / 'CREDITS.md', ROOT / 'CREDITS.md'),
    ]
    for source, _ in copies:
        if not source.exists():
            print(f'Missing theme file: {source.relative_to(ROOT)}', file=sys.stderr)
            return 1

    for source, destination in copies:
        shutil.copyfile(source, destination)
        print(f'Copied {source.relative_to(ROOT)} -> {destination.relative_to(ROOT)}')

    index = ROOT / 'themes' / 'README.md'
    if not index.exists():
        print('Missing themes/README.md', file=sys.stderr)
        return 1
    text = index.read_text(encoding='utf-8')
    pattern = r"^(## (?:Frieren: Beyond Journey's End|Chainsaw Man)) \((?:active|saved)\)$"

    def relabel(match):
        heading = match.group(1)
        state = 'active' if heading == f'## {label}' else 'saved'
        return f'{heading} ({state})'

    updated, count = re.subn(pattern, relabel, text, flags=re.M)
    if count == 0:
        print('No active/saved theme headings found in themes/README.md', file=sys.stderr)
        return 1
    if updated != text:
        index.write_text(updated, encoding='utf-8')
        print(f'Updated themes/README.md: {label} is active')
    else:
        print(f'themes/README.md already lists {label} as active')
    return 0


if __name__ == '__main__':
    sys.exit(main())
