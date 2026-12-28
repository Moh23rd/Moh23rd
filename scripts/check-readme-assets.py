#!/usr/bin/env python3
"""Checks every image and link in the profile README files.

Checks the active root README.md and CREDITS.md and both saved theme copies in
themes/frieren/ and themes/chainsaw-man/. The READMEs load images saved in this
repository, the snake on the output branch, and the profile views badge from
hits.sh. This script requests each unique image and checks that it is a real
image. It also requests every unique plain link in the README and CREDITS
files. A broken or missing image or link, or a missing theme file, fails the
run; a slow response is marked SLOW in the report, and a site that blocks
automated checks (HTTP 401, 403, 405, 406 or 429) is marked BLOCKED and does
not fail the run.
"""
import concurrent.futures
import os
import random
import re
import sys
import struct
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEMES = [
    ('active', ROOT / 'README.md', ROOT / 'CREDITS.md'),
    ('frieren', ROOT / 'themes' / 'frieren' / 'README.md', ROOT / 'themes' / 'frieren' / 'CREDITS.md'),
    ('chainsaw-man', ROOT / 'themes' / 'chainsaw-man' / 'README.md', ROOT / 'themes' / 'chainsaw-man' / 'CREDITS.md'),
]
SLOW_MS = 8000
TIMEOUT = 25
TRIES = 5
MAX_WORKERS = 3
MAX_BYTES = 8 * 1024 * 1024
LINK_READ_BYTES = 64 * 1024
BLOCKED_CODES = (401, 403, 405, 406, 429)
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; moh23rd-profile-image-check/1.0)',
    'Accept': 'image/svg+xml,image/webp,image/png,image/*;q=0.8,*/*;q=0.1',
}
LINK_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; moh23rd-profile-link-check/1.0)',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
}


def read_image_urls(path):
    """Return every image URL from src and srcset, in README order."""
    text = path.read_text(encoding='utf-8')
    urls = []

    def add(value, many):
        # README markdown escapes literal ampersands as &amp;. Only undo that;
        # HTML5 unescaping would turn '&center=true' into '¢er=true'.
        value = value.replace('&amp;', '&')
        # Only srcset is a comma-separated list. A URL in src can contain
        # commas (for example a color list), so keep src as one value.
        for part in (value.split(',') if many else [value]):
            bits = part.strip().split()
            if not bits:
                continue
            url = bits[0]
            if url.startswith(('http://', 'https://')) and url not in urls:
                urls.append(url)

    for value in re.findall(r'\bsrc="([^"]+)"', text):
        add(value, False)
    for value in re.findall(r'\bsrcset="([^"]+)"', text):
        add(value, True)
    return urls


def read_link_urls(paths, image_urls):
    """Return every plain URL in the given files, except image URLs."""
    urls = []
    for path in paths:
        if not path.exists():
            continue
        text = path.read_text(encoding='utf-8')
        for found in re.findall(r'https?://[^\s<>()"\']+', text):
            url = found.rstrip('.,;:')
            if url and url not in image_urls and url not in urls:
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


def sleep_before_retry(attempt, error=None):
    """Back off further on each retry, and honour Retry-After when given."""
    delay = min(30, 2 ** (attempt + 1))
    if isinstance(error, urllib.error.HTTPError):
        try:
            delay = max(delay, min(30, float(error.headers.get('Retry-After', ''))))
        except (TypeError, ValueError):
            pass
    time.sleep(delay + random.uniform(0, 0.5))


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
            if attempt + 1 < TRIES:
                sleep_before_retry(attempt, error)
        except Exception as error:  # network errors, timeouts and bad URLs
            last_error = f'{type(error).__name__}: {error}'
            if attempt + 1 < TRIES:
                sleep_before_retry(attempt)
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


def check_link(url):
    started = time.monotonic()
    last_error = 'request failed'
    for attempt in range(TRIES):
        try:
            request = urllib.request.Request(url, headers=LINK_HEADERS)
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                status = getattr(response, 'status', 200)
                final_url = response.geturl()
                response.read(LINK_READ_BYTES)
            ms = int((time.monotonic() - started) * 1000)
            if status != 200:
                last_error = f'HTTP {status}'
                break
            return {
                'url': url,
                'ok': True,
                'blocked': False,
                'ms': ms,
                'status': status,
                'final_url': final_url,
                'slow': ms > SLOW_MS,
                'error': '',
            }
        except urllib.error.HTTPError as error:
            if error.code in BLOCKED_CODES:
                ms = int((time.monotonic() - started) * 1000)
                return {
                    'url': url,
                    'ok': True,
                    'blocked': True,
                    'ms': ms,
                    'status': error.code,
                    'final_url': url,
                    'slow': False,
                    'error': f'HTTP {error.code} (site blocks automated checks)',
                }
            last_error = f'HTTP {error.code}'
            if error.code not in (408, 500, 502, 503, 504):
                break
            if attempt + 1 < TRIES:
                sleep_before_retry(attempt, error)
        except Exception as error:  # network errors, timeouts and bad URLs
            last_error = f'{type(error).__name__}: {error}'
            if attempt + 1 < TRIES:
                sleep_before_retry(attempt)
    ms = int((time.monotonic() - started) * 1000)
    return {
        'url': url,
        'ok': False,
        'blocked': False,
        'ms': ms,
        'status': 0,
        'final_url': url,
        'slow': False,
        'error': last_error,
    }


def short_url(url):
    return url if len(url) <= 120 else url[:117] + '...'


def main():
    problems = []
    themes = []
    image_urls = []
    for name, readme, credits in THEMES:
        label = readme.relative_to(ROOT).as_posix()
        if not readme.exists():
            problems.append(f'{label} not found')
            continue
        urls = read_image_urls(readme)
        if not urls:
            problems.append(f'No image URLs found in {label}')
            continue
        themes.append((name, readme, credits, urls))
        for url in urls:
            if url not in image_urls:
                image_urls.append(url)
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1

    image_set = set(image_urls)
    link_urls = []
    theme_links = {}
    for name, readme, credits, _ in themes:
        links = read_link_urls([readme, credits], image_set)
        theme_links[name] = links
        for url in links:
            if url not in link_urls:
                link_urls.append(url)
    summary = '; '.join(
        f'{name} {len(urls)} images / {len(theme_links[name])} links'
        for name, _, _, urls in themes
    )
    print(f'Themes: {summary}', flush=True)
    print(f'Checking {len(image_urls)} unique README images across {len(themes)} themes...', flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        image_results = list(pool.map(check_one, image_urls))
    passed_images = [r for r in image_results if r['ok']]
    failed_images = [r for r in image_results if not r['ok']]
    slow_images = [r for r in passed_images if r['slow']]
    for r in image_results:
        if r['ok']:
            label = 'SLOW' if r['slow'] else 'OK  '
            print(f"{label} {r['ms']:5d} ms  {r['bytes']:7d} B  {r['kind']:<14} {short_url(r['url'])}")
        else:
            print(f"FAIL {r['ms']:5d} ms  {r['error']}: {short_url(r['url'])}")

    link_results = []
    if link_urls:
        print(f'\nChecking {len(link_urls)} unique README and CREDITS links across themes...', flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            link_results = list(pool.map(check_link, link_urls))
    passed_links = [r for r in link_results if r['ok'] and not r['blocked']]
    blocked_links = [r for r in link_results if r['ok'] and r['blocked']]
    failed_links = [r for r in link_results if not r['ok']]
    slow_links = [r for r in passed_links if r['slow']]
    for r in link_results:
        if r['ok'] and r['blocked']:
            print(f"SKIP {r['ms']:5d} ms  {r['error']}  {short_url(r['url'])}")
        elif r['ok']:
            label = 'SLOW' if r['slow'] else 'OK  '
            redirect = f" -> {short_url(r['final_url'])}" if r['final_url'] != r['url'] else ''
            print(f"{label} {r['ms']:5d} ms  HTTP {r['status']}  {short_url(r['url'])}{redirect}")
        else:
            print(f"FAIL {r['ms']:5d} ms  {r['error']}: {short_url(r['url'])}")

    lines = [
        '# README image and link check',
        '',
        f'Checked {len(themes)} theme file sets (active root files, themes/frieren, themes/chainsaw-man).',
        '',
        '| Theme | Images | Links |',
        '| --- | --- | --- |',
    ]
    for name, _, _, urls in themes:
        lines.append(f'| {name} | {len(urls)} | {len(theme_links[name])} |')
    lines += [
        '',
        f"Checked {len(image_results)} unique images: {len(passed_images)} passed, {len(failed_images)} failed, {len(slow_images)} slow (over {SLOW_MS // 1000} s).",
        '',
        '| Result | Time | Size | Type | URL |',
        '| --- | --- | --- | --- | --- |',
    ]
    for r in image_results:
        state = 'FAIL' if not r['ok'] else ('SLOW' if r['slow'] else 'OK')
        detail = r['error'] if not r['ok'] else r['kind']
        lines.append(
            f"| {state} | {r['ms']} ms | {r['bytes']} B | {detail} | {r['url'].replace('|', '%7C')} |"
        )
    lines += [
        '',
        f"Checked {len(link_results)} unique links: {len(passed_links)} passed, {len(blocked_links)} blocked, {len(failed_links)} failed, {len(slow_links)} slow (over {SLOW_MS // 1000} s).",
        '',
        '| Result | Time | HTTP | Detail | URL |',
        '| --- | --- | --- | --- | --- |',
    ]
    for r in link_results:
        if not r['ok']:
            state = 'FAIL'
            detail = r['error'].replace('|', '%7C')
        elif r['blocked']:
            state = 'BLOCKED'
            detail = r['error'].replace('|', '%7C')
        else:
            state = 'SLOW' if r['slow'] else 'OK'
            detail = r['final_url'] if r['final_url'] != r['url'] else ''
        lines.append(
            f"| {state} | {r['ms']} ms | {r['status']} | {detail} | {r['url'].replace('|', '%7C')} |"
        )
    lines.append('')
    report = '\n'.join(lines)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as handle:
            handle.write(report + '\n')
    print(f'\nImages: {len(passed_images)} passed, {len(failed_images)} failed, {len(slow_images)} slow')
    print(f'Links: {len(passed_links)} passed, {len(blocked_links)} blocked, {len(failed_links)} failed, {len(slow_links)} slow')
    return 1 if (failed_images or failed_links) else 0


if __name__ == '__main__':
    sys.exit(main())
