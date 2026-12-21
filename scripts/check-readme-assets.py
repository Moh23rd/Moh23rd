#!/usr/bin/env python3
"""Checks every image that the profile README loads.

The README uses images from GitHub and from a few outside image services
(typing text, dividers, stats cards, streak card). This script requests each
image, checks that it is a real image, and writes a short report. A broken or
missing image fails the run; a slow image is marked SLOW in the report.
"""
import concurrent.futures
import os
import re
import sys
import struct
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / 'README.md'
SLOW_MS = 8000
TIMEOUT = 25
TRIES = 3
MAX_BYTES = 8 * 1024 * 1024
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; moh23rd-profile-image-check/1.0)',
    'Accept': 'image/svg+xml,image/webp,image/png,image/*;q=0.8,*/*;q=0.1',
}


def read_image_urls(path):
    """Return every image URL from src and srcset, in README order."""
    text = path.read_text(encoding='utf-8')
    urls = []
    for value in re.findall(r'\b(?:src|srcset)="([^"]+)"', text):
        # README markdown escapes literal ampersands as &amp;. Only undo that;
        # HTML5 unescaping would turn '&center=true' into '¢er=true'.
        value = value.replace('&amp;', '&')
        for part in value.split(','):
            bits = part.strip().split()
            if not bits:
                continue
            url = bits[0]
            if url.startswith(('http://', 'https://')) and url not in urls:
                urls.append(url)
    return urls


def image_kind(data):
    """Return (kind, error) for the bytes of an image response."""
    head = data.lstrip()[:300].lower()
    if b'<svg' in head or (head.startswith(b'<?xml') and b'<svg' in data[:4096].lower()):
        try:
            root = ET.fromstring(data)
        except ET.ParseError as error:
            return None, f'invalid SVG: {error}'
        tag = root.tag.split('}')[-1].lower()
        if tag != 'svg':
            return None, f'XML root is {tag}, not svg'
        if len(data) < 180:
            return None, 'SVG is too small'
        return 'svg', None
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        if len(data) < 24:
            return None, 'PNG is too small'
        width, height = struct.unpack('>II', data[16:24])
        if not width or not height:
            return None, 'PNG has no size'
        return f'png {width}x{height}', None
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        if len(data) < 200:
            return None, 'WebP is too small'
        return 'webp', None
    if data[:3] == b'\xff\xd8\xff':
        if len(data) < 500:
            return None, 'JPEG is too small'
        return 'jpeg', None
    if data[:6] in (b'GIF87a', b'GIF89a'):
        if len(data) < 100:
            return None, 'GIF is too small'
        return 'gif', None
    return None, 'response is not an image'


def check_one(url):
    started = time.monotonic()
    last_error = 'request failed'
    for attempt in range(TRIES):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                status = getattr(response, 'status', 200)
                content_type = response.headers.get('Content-Type', '')
                data = response.read(MAX_BYTES + 1)
            ms = int((time.monotonic() - started) * 1000)
            if status != 200:
                last_error = f'HTTP {status}'
                break
            if len(data) > MAX_BYTES:
                last_error = 'image is larger than 8 MB'
                break
            kind, error = image_kind(data)
            if error:
                last_error = error
                break
            slow = ms > SLOW_MS
            return {
                'url': url,
                'ok': True,
                'ms': ms,
                'bytes': len(data),
                'kind': kind,
                'slow': slow,
                'content_type': content_type,
                'error': '',
            }
        except urllib.error.HTTPError as error:
            last_error = f'HTTP {error.code}'
            if error.code not in (429, 500, 502, 503, 504):
                break
        except Exception as error:  # network errors, timeouts and bad URLs
            last_error = f'{type(error).__name__}: {error}'
        if attempt + 1 < TRIES:
            time.sleep(2 * (attempt + 1))
    ms = int((time.monotonic() - started) * 1000)
    return {
        'url': url,
        'ok': False,
        'ms': ms,
        'bytes': 0,
        'kind': '',
        'slow': False,
        'content_type': '',
        'error': last_error,
    }


def short_url(url):
    return url if len(url) <= 120 else url[:117] + '...'


def main():
    if not README.exists():
        print(f'README.md not found at {README}', file=sys.stderr)
        return 1
    urls = read_image_urls(README)
    if not urls:
        print('No image URLs found in README.md', file=sys.stderr)
        return 1
    print(f'Checking {len(urls)} README images...', flush=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(check_one, url) for url in urls]
        for future in futures:
            results.append(future.result())

    passed = [r for r in results if r['ok']]
    failed = [r for r in results if not r['ok']]
    slow = [r for r in passed if r['slow']]

    for r in results:
        if r['ok']:
            label = 'SLOW' if r['slow'] else 'OK  '
            print(f"{label} {r['ms']:5d} ms  {r['bytes']:7d} B  {r['kind']:<14} {short_url(r['url'])}")
        else:
            print(f"FAIL {r['ms']:5d} ms  {r['error']}: {short_url(r['url'])}")

    lines = [
        '# README image check',
        '',
        f"Checked {len(results)} images: {len(passed)} passed, {len(failed)} failed, {len(slow)} slow (over {SLOW_MS // 1000} s).",
        '',
        '| Result | Time | Size | Type | URL |',
        '| --- | --- | --- | --- | --- |',
    ]
    for r in results:
        state = 'FAIL' if not r['ok'] else ('SLOW' if r['slow'] else 'OK')
        detail = r['error'] if not r['ok'] else r['kind']
        lines.append(
            f"| {state} | {r['ms']} ms | {r['bytes']} B | {detail} | {r['url'].replace('|', '%7C')} |"
        )
    lines.append('')
    report = '\n'.join(lines)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as handle:
            handle.write(report + '\n')
    print(f'\n{len(passed)} passed, {len(failed)} failed, {len(slow)} slow')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
