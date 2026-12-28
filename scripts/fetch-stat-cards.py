#!/usr/bin/env python3
"""Fetches the streak and profile summary cards for both profile themes.

Frieren (active README) cards go to assets/frieren/cards/.
Chainsaw Man (themes/chainsaw-man) cards stay in assets/cards/.

The README loads the saved SVG files from this repository. That avoids the
long image cache on the card services' own URLs. Run from the repo root:

    python3 scripts/fetch-stat-cards.py

Each request carries a fresh query value so the services do not return an
old cached copy. Both responses must be valid SVG cards with the expected
text. If any request fails, the workflow fails and the old files stay.

Both services can show old totals for hours or longer. To keep the cards
current, the contribution total and public repo count are replaced with live
values from the GitHub profile pages. The chart and streak details stay as
served.
"""
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARD_SETS = [
    {
        'theme': 'Frieren',
        'dir': ROOT / 'assets' / 'frieren' / 'cards',
        'cards': [
            {
                'name': 'profile-summary',
                'url': (
                    'https://github-profile-summary-cards.vercel.app/api/cards/profile-details'
                    '?username=Moh23rd&theme=github_dark&bg_color=0B1326&title_color=E7C57A'
                    '&text_color=E9F0FB&icon_color=7FB4FF&border_color=223763&chart_color=7FB4FF'
                ),
                'texts': ('Contributions on GitHub',),
            },
            {
                'name': 'streak',
                'url': (
                    'https://streak-stats.demolab.com/?user=Moh23rd&theme=dark&hide_border=true'
                    '&ring=E7C57A&fire=7FB4FF&currStreakLabel=E7C57A&background=0B1326'
                    '&stroke=E7C57A20&sideLabels=E9F0FB&dates=9DB0D4&currStreakNum=E9F0FB'
                    '&sideNums=E9F0FB'
                ),
                'texts': ('Total Contributions', 'Current Streak', 'Longest Streak'),
            },
        ],
    },
    {
        'theme': 'Chainsaw Man',
        'dir': ROOT / 'assets' / 'cards',
        'cards': [
            {
                'name': 'profile-summary',
                'url': (
                    'https://github-profile-summary-cards.vercel.app/api/cards/profile-details'
                    '?username=Moh23rd&theme=github_dark&bg_color=0D0D0D&title_color=FF3B30'
                    '&text_color=F2E9E4&icon_color=FF3B30&border_color=4A0A0F&chart_color=FF3B30'
                ),
                'texts': ('Contributions on GitHub',),
            },
            {
                'name': 'streak',
                'url': (
                    'https://streak-stats.demolab.com/?user=Moh23rd&theme=dark&hide_border=true'
                    '&ring=FF3B30&fire=E11D2E&currStreakLabel=FF3B30&background=0D0D0D'
                    '&stroke=FF3B3020&sideLabels=F2E9E4&dates=F2E9E4&currStreakNum=F2E9E4'
                    '&sideNums=F2E9E4'
                ),
                'texts': ('Total Contributions', 'Current Streak', 'Longest Streak'),
            },
        ],
    },
]
TIMEOUT = 30
TRIES = 3
MAX_BYTES = 256 * 1024
MAX_PAGE_BYTES = 4 * 1024 * 1024
USER = 'Moh23rd'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; moh23rd-profile-card-refresh/1.0)',
    'Accept': 'image/svg+xml,image/*;q=0.8,*/*;q=0.1',
}


def fetch(url, headers=None, max_bytes=MAX_BYTES):
    sep = '&' if '?' in url else '?'
    url = f'{url}{sep}_refresh={time.time_ns()}'
    last_error = 'request failed'
    for attempt in range(TRIES):
        try:
            request = urllib.request.Request(url, headers=headers or HEADERS)
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                data = response.read(max_bytes + 1)
        except urllib.error.HTTPError as error:
            last_error = f'HTTP {error.code}'
            if error.code not in (429, 500, 502, 503, 504):
                break
        except Exception as error:
            last_error = f'{type(error).__name__}: {error}'
        else:
            if len(data) > max_bytes:
                raise ValueError(f'response is larger than {max_bytes // 1024} KB')
            return data.decode('utf-8')
        if attempt + 1 < TRIES:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(last_error)


def validate(card, text):
    stripped = text.strip()
    if not (stripped.startswith('<svg') or stripped.startswith('<?xml')):
        raise ValueError('response is not an SVG')
    try:
        root = ET.fromstring(text)
    except ET.ParseError as error:
        raise ValueError(f'invalid SVG: {error}') from error
    if root.tag.split('}')[-1].lower() != 'svg':
        raise ValueError(f'XML root is {root.tag}, not svg')
    if '<script' in text.lower():
        raise ValueError('SVG contains a script')
    for phrase in card['texts']:
        if phrase not in text:
            raise ValueError(f'SVG is missing "{phrase}"')


def live_totals():
    """Read the current contribution total and public repo count from GitHub."""
    page_headers = {
        'User-Agent': HEADERS['User-Agent'],
        'Accept': 'text/html,application/xhtml+xml',
    }
    page = fetch(
        f'https://github.com/users/{USER}/contributions',
        headers=page_headers,
        max_bytes=MAX_PAGE_BYTES,
    )
    match = re.search(r'([\d,]+)\s+contributions?\s+in the last year', page)
    if not match:
        raise ValueError('contributions page has no yearly total')
    total = int(match.group(1).replace(',', ''))
    profile = fetch(
        f'https://github.com/{USER}',
        headers=page_headers,
        max_bytes=MAX_PAGE_BYTES,
    )
    match = re.search(
        r'>\s*Repositories\s*<span[^>]*\bclass="Counter"[^>]*>([\d,]+)</span>',
        profile)
    if not match:
        raise ValueError('profile page has no public repo count')
    repos = int(match.group(1).replace(',', ''))
    return {'total': total, 'repos': repos}


def apply_counts(svg, total, repos):
    """Put the live contribution and public repo counts into the card text."""
    svg, count = re.subn(
        r'(<text\b[^>]*>)[^<]*Contributions on GitHub(</text>)',
        lambda m: f'{m.group(1)}{total:,} Contributions on GitHub{m.group(2)}',
        svg, count=1)
    if count != 1:
        raise ValueError('card has no contribution count line')
    svg, count = re.subn(
        r'(<text\b[^>]*>)[^<]*Public Repos?(</text>)',
        lambda m: f'{m.group(1)}{repos} Public Repo{"s" if repos != 1 else ""}{m.group(2)}',
        svg, count=1)
    if count != 1:
        raise ValueError('card has no public repo count line')
    return svg


def apply_streak_total(svg, total):
    """Put the live contribution total into the streak card."""
    svg, count = re.subn(
        r'(<!--\s*Total Contributions big number\s*-->.*?<text\b[^>]*>\s*)[\d,]+(?=\s*</text>)',
        lambda m: f'{m.group(1)}{total:,}',
        svg, count=1, flags=re.S)
    if count != 1:
        raise ValueError('streak card has no total contributions number')
    return svg


def main():
    results = []
    try:
        totals = live_totals()
    except Exception as error:
        print(f'ERROR: live totals: {error}', file=sys.stderr)
        return 1
    print(f"Live totals: {totals['total']:,} contributions, {totals['repos']} public repos")
    for card_set in CARD_SETS:
        for card in card_set['cards']:
            label = f"{card_set['theme']} {card['name']} card"
            print(f'Fetching {label}')
            try:
                text = fetch(card['url'])
                validate(card, text)
                if card['name'] == 'profile-summary':
                    text = apply_counts(text, totals['total'], totals['repos'])
                    validate(card, text)
                elif card['name'] == 'streak':
                    text = apply_streak_total(text, totals['total'])
                    validate(card, text)
            except Exception as error:
                print(f'ERROR: {label}: {error}', file=sys.stderr)
                return 1
            results.append((card_set['dir'], card['name'], text))
    for directory, name, text in results:
        directory.mkdir(parents=True, exist_ok=True)
        destination = directory / f'{name}.svg'
        destination.write_text(text, encoding='utf-8')
        print(f"Saved {destination.relative_to(ROOT)} ({len(text.encode('utf-8'))} bytes)")
    return 0


if __name__ == '__main__':
    sys.exit(main())
