#!/usr/bin/env python3
"""Fetches the streak and profile summary cards into assets/cards/.

The README loads the saved SVG files from this repository. That avoids the
long image cache on the card services' own URLs. Run from the repo root:

    python3 scripts/fetch-stat-cards.py

Each request carries a fresh query value so the services do not return an
old cached copy. Both responses must be valid SVG cards with the expected
text. If either request fails, the workflow fails and the old files stay.

The profile summary service can show old totals for hours or longer. To keep
the summary card current, the contribution count, the public repo count and
the small monthly contribution chart are rebuilt from live GitHub data. The
chart uses the same smooth curve style as the card service. If the live data
does not fit the card, only the counts change and the chart stays as served.
"""
import html
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / 'assets' / 'cards'
TIMEOUT = 30
TRIES = 3
MAX_BYTES = 256 * 1024
MAX_PAGE_BYTES = 4 * 1024 * 1024
USER = 'Moh23rd'
NUMBER = r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; moh23rd-profile-card-refresh/1.0)',
    'Accept': 'image/svg+xml,image/*;q=0.8,*/*;q=0.1',
}
CARDS = [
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
]


def fetch(url, headers=None, cache_bust=True, max_bytes=MAX_BYTES):
    if cache_bust:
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
    """Read the current contribution total, monthly counts and public repo count."""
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
    monthly = monthly_contributions(page)
    if monthly is None or sum(monthly.values()) != total:
        monthly = None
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
    return {'total': total, 'repos': repos, 'monthly': monthly}


def monthly_contributions(page):
    """Sum the public contribution calendar by month of year (YYYY-MM)."""
    dates = {}
    for tag in re.findall(r'<td\b[^>]*>', page):
        if 'ContributionCalendar-day' not in tag:
            continue
        day = re.search(r'\bdata-date="(\d{4}-\d{2}-\d{2})"', tag)
        cell = re.search(r'\bid="([^"]+)"', tag)
        if day and cell:
            dates[cell.group(1)] = day.group(1)
    monthly = {}
    tips = re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>', page, flags=re.S)
    for cell, tooltip in tips:
        day = dates.get(cell)
        if not day:
            continue
        match = re.match(r'\s*(No|\d[\d,]*)\s+contributions?\s+on\b', html.unescape(tooltip))
        if not match:
            continue
        count = 0 if match.group(1) == 'No' else int(match.group(1).replace(',', ''))
        monthly[day[:7]] = monthly.get(day[:7], 0) + count
    return monthly or None


def months_between(first, last):
    """Return YYYY-MM strings from first to last, inclusive."""
    year, month = (int(part) for part in first.split('-'))
    last_year, last_month = (int(part) for part in last.split('-'))
    months = []
    while (year, month) <= (last_year, last_month):
        months.append(f'{year:04d}-{month:02d}')
        if month == 12:
            year, month = year + 1, 1
        else:
            month += 1
    return months


def chart_months(svg):
    """Read the chart month labels (YY/MM) and expand them to YYYY-MM."""
    labels = re.findall(r'>\s*(\d{2})/(\d{2})\s*<', svg)
    if len(labels) < 2:
        raise ValueError('chart has no month labels')
    if not all(1 <= int(month) <= 12 for _, month in labels):
        raise ValueError('chart month labels are invalid')
    first = f'20{labels[0][0]}-{labels[0][1]}'
    last = f'20{labels[-1][0]}-{labels[-1][1]}'
    if first > last:
        raise ValueError('chart month labels are out of order')
    months = months_between(first, last)
    if len(months) > 24:
        raise ValueError('chart covers too many months')
    return months


def chart_y_max(svg):
    """Read the top value of the chart y axis."""
    ticks = re.findall(
        r'<g\b[^>]*transform="translate\(0,(-?[\d.]+)\)"[^>]*>(.*?)</g>',
        svg, flags=re.S)
    values = []
    for _, inner in ticks:
        match = re.search(r'<text\b[^>]*>([\d,]+)</text>', inner)
        if match:
            values.append(int(match.group(1).replace(',', '')))
    if not values or min(values) != 0 or max(values) == 0:
        raise ValueError('chart y axis is not usable')
    return max(values)


def _sign(x):
    return -1 if x < 0 else 1


def _slope3(x0, y0, x1, y1, x2, y2):
    """Tangent at the middle point of three, kept flat where the data turns."""
    h0 = x1 - x0
    h1 = x2 - x1
    s0 = (y1 - y0) / h0
    s1 = (y2 - y1) / h1
    p = (s0 * h1 + s1 * h0) / (h0 + h1)
    return (_sign(s0) + _sign(s1)) * min(abs(s0), abs(s1), 0.5 * abs(p)) or 0


def _slope2(x0, y0, x1, y1, t):
    """One-sided tangent for the first or last point."""
    h = x1 - x0
    return (3 * (y1 - y0) / h - t) / 2 if h else t


def _curve_segments(points, start):
    """Cubic segments through points, in the style of d3's curveMonotoneX."""
    segments = []
    x0 = x1 = y0 = y1 = t0 = None
    count = 0

    def bezier(start_t, end_t):
        dx = (x1 - x0) / 3
        segments.append(('C', x0 + dx, y0 + dx * start_t, x1 - dx, y1 - dx * end_t, x1, y1))

    for x, y in points:
        if count == 0:
            segments.append((start, x, y))
            x0 = x1 = x
            y0 = y1 = y
            count = 1
            continue
        if count == 1:
            x0, y0 = x1, y1
            x1, y1 = x, y
            count = 2
            continue
        t1 = _slope3(x0, y0, x1, y1, x, y)
        if count == 2:
            bezier(_slope2(x0, y0, x1, y1, t1), t1)
            count = 3
        else:
            bezier(t0, t1)
        x0, y0 = x1, y1
        x1, y1, t0 = x, y, t1
    if count == 2:
        segments.append(('L', x1, y1))
    elif count == 3:
        bezier(t0, _slope2(x0, y0, x1, y1, t0))
    return segments


def _path_text(segments):
    def num(value):
        rounded = round(value, 6)
        if rounded == int(rounded):
            return str(int(rounded))
        return repr(rounded)

    parts = []
    for segment in segments:
        if segment[0] in ('M', 'L'):
            parts.append(f'{segment[0]}{num(segment[1])},{num(segment[2])}')
        else:
            parts.append('C' + ','.join(num(value) for value in segment[1:]))
    return ''.join(parts)


def area_path(xs, values, baseline, y_max):
    """Build the filled chart outline: top curve left to right, flat base back."""
    top = [(x, baseline - value / y_max * baseline) for x, value in zip(xs, values)]
    base = [(x, baseline) for x in reversed(xs)]
    return _path_text(_curve_segments(top, 'M') + _curve_segments(base, 'L')) + 'Z'


def path_commands(d):
    commands = []
    for cmd, body in re.findall(r'([MLCZ])([^MLCZ]*)', d):
        commands.append((cmd, [float(value) for value in re.findall(NUMBER, body)]))
    return commands


def same_path(first, second):
    a = path_commands(first)
    b = path_commands(second)
    if [cmd for cmd, _ in a] != [cmd for cmd, _ in b]:
        return False
    return all(
        len(pa) == len(pb) and all(abs(x - y) <= 1e-4 for x, y in zip(pa, pb))
        for (_, pa), (_, pb) in zip(a, b)
    )


def redraw_chart(svg, monthly, total):
    """Replace the card's area curve with one drawn from live monthly counts."""
    pattern = re.compile(r'(<g\b[^>]*class="gpsc-chart"[^>]*>\s*<path\b[^>]*\bd=")([^"]+)(")')
    match = pattern.search(svg)
    if not match:
        raise ValueError('no chart path found')
    d = match.group(2)
    if 'L' not in d:
        raise ValueError('chart path has no base line')
    top, rest = d.split('L', 1)
    base = re.match(rf'({NUMBER}),({NUMBER})', rest)
    if not base:
        raise ValueError('chart path has no base point')
    baseline = float(base.group(2))
    points = []
    for command, body in re.findall(r'([MC])([^MCZ]*)', top):
        values = [float(value) for value in re.findall(NUMBER, body)]
        if command == 'M':
            if points or len(values) != 2:
                raise ValueError('chart path has a bad start')
        elif len(values) != 6:
            raise ValueError('chart path has a bad curve')
        points.append((values[-2], values[-1]))
    if len(points) < 3 or baseline <= 0:
        raise ValueError('chart path has too few points')
    xs = [x for x, _ in points]
    if any(x2 <= x1 for x1, x2 in zip(xs, xs[1:])):
        raise ValueError('chart path points are out of order')
    y_max = chart_y_max(svg)
    months = chart_months(svg)
    if len(months) != len(xs):
        raise ValueError('chart months do not match the chart points')
    old_values = [(baseline - y) / baseline * y_max for _, y in points]
    if any(abs(value - round(value)) > 1e-6 for value in old_values):
        raise ValueError('chart values are not whole numbers')
    old_values = [round(value) for value in old_values]
    if any(value < 0 or value > y_max for value in old_values):
        raise ValueError('chart values are outside the axis')
    if not same_path(d, area_path(xs, old_values, baseline, y_max)):
        raise ValueError('chart curve style does not match')
    values = [monthly.get(month, 0) for month in months]
    if sum(values) != total:
        raise ValueError('monthly chart does not add up to the yearly total')
    if max(values) > y_max:
        raise ValueError('monthly chart needs a taller axis')
    new_d = area_path(xs, values, baseline, y_max)
    return svg[:match.start(2)] + new_d + svg[match.end(2):]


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


def correct_summary(svg):
    """Make the summary card show live GitHub totals and chart."""
    totals = live_totals()
    print(f"Live totals: {totals['total']:,} contributions, {totals['repos']} public repos")
    svg = apply_counts(svg, totals['total'], totals['repos'])
    if totals['monthly'] is None:
        print('Live monthly counts are incomplete; chart stays as served')
        return svg
    try:
        svg = redraw_chart(svg, totals['monthly'], totals['total'])
        print('Chart redrawn from live monthly counts')
    except ValueError as error:
        print(f'Chart stays as served: {error}')
    return svg


def main():
    results = []
    for card in CARDS:
        print(f"Fetching {card['name']} card")
        try:
            text = fetch(card['url'])
            validate(card, text)
            if card['name'] == 'profile-summary':
                text = correct_summary(text)
                validate(card, text)
        except Exception as error:
            print(f"ERROR: {card['name']}: {error}", file=sys.stderr)
            return 1
        results.append((card['name'], text))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, text in results:
        destination = OUT_DIR / f'{name}.svg'
        destination.write_text(text, encoding='utf-8')
        print(f"Saved {destination.relative_to(ROOT)} ({len(text.encode('utf-8'))} bytes)")
    return 0


if __name__ == '__main__':
    sys.exit(main())
