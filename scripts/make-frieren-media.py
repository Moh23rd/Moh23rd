#!/usr/bin/env python3
"""Builds the Frieren official media files for the profile README.

Sources (all official):
  - Key visual: Season 2 key visual from the official anime site frieren-anime.jp
  - Top clip: creditless Season 1 opening from the official anime X account
    (@Anime_Frieren), cut to a short silent 680x284 loop
  - Wide visual: a still from the official Season 2 main PV posted by the
    same official X account, resized to 1200x675

Rounded corners are baked into each image. The script uses ffmpeg to read the
videos and Pillow to resize, mask and encode the WebP files.

Usage:
  python3 scripts/make-frieren-media.py

Optional environment:
  FRIEREN_SRC_DIR  folder to cache the downloaded source videos and key visual
  FFMPEG           path to the ffmpeg binary
"""
import os
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'frieren' / 'official'

SOURCES = {
    'op.mp4': 'https://video.twimg.com/amplify_video/1707301432049991680/vid/avc1/1280x720/zzLjEL8DtJkF1f6N.mp4?tag=14',
    'pv2.mp4': 'https://video.twimg.com/amplify_video/2010170341784727552/vid/avc1/1920x1080/GZS1RsGx-xYfRcrh.mp4?tag=21',
    'kv9.jpg': 'https://frieren-anime.jp/wp-content/themes/frieren_2023/assets/img/top/top/9_visual.jpg',
}
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
}
CLIP = {
    'start': 11.0,
    'duration': 3.8,
    'fps': 13,
    'width': 680,
    'height': 284,
    'crop_top': 93,
    'radius': 16,
    'quality': 68,
}
VALLEY = {'time': 5.8, 'width': 1200, 'height': 675, 'radius': 18, 'quality': 84}
POSTER = {'width': 600, 'height': 859, 'radius': 16, 'quality': 84}


def find_ffmpeg():
    for candidate in [os.environ.get('FFMPEG'), 'ffmpeg']:
        if candidate and shutil.which(candidate):
            return shutil.which(candidate)
    raise RuntimeError('ffmpeg was not found. Install ffmpeg or set FFMPEG.')


def source_dir():
    folder = Path(os.environ.get('FRIEREN_SRC_DIR') or Path(tempfile.gettempdir()) / 'moh-frieren-source')
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def fetch_source(folder, name):
    path = folder / name
    if path.exists() and path.stat().st_size > 10_000:
        return path
    req = urllib.request.Request(SOURCES[name], headers=HEADERS)
    with urllib.request.urlopen(req, timeout=180) as response:
        data = response.read()
    path.write_bytes(data)
    print(f'downloaded {name}: {len(data)} bytes')
    return path


def round_mask(size, radius):
    w, h = size
    scale = 4
    mask = Image.new('L', (w * scale, h * scale), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, w * scale - 1, h * scale - 1), radius=radius * scale, fill=255)
    return mask.resize(size, Image.LANCZOS)


def save_webp(img, path, radius, quality):
    img = img.convert('RGBA')
    img.putalpha(round_mask(img.size, radius))
    img.save(path, 'WEBP', quality=quality, method=6)
    print(f'{path.name}: {img.size[0]}x{img.size[1]}, {path.stat().st_size} bytes')


def build_clip(ffmpeg, op_path, out_path):
    tmp = Path(tempfile.mkdtemp(prefix='moh-frieren-clip-'))
    try:
        crop = f'crop=1280:534:0:{CLIP["crop_top"]}'
        vf = f'{crop},fps={CLIP["fps"]},scale={CLIP["width"]}:{CLIP["height"]}:flags=lanczos'
        subprocess.run([
            ffmpeg, '-y', '-hide_banner', '-loglevel', 'error',
            '-ss', str(CLIP['start']), '-t', str(CLIP['duration']),
            '-i', str(op_path), '-vf', vf, str(tmp / 'f-%03d.png'),
        ], check=True)
        frames = sorted(tmp.glob('f-*.png'))
        if not frames:
            raise RuntimeError('ffmpeg produced no clip frames')
        images = []
        for frame in frames:
            img = Image.open(frame).convert('RGBA')
            img.putalpha(round_mask(img.size, CLIP['radius']))
            images.append(img)
        durations = []
        elapsed = 0
        for i in range(len(images)):
            target = round((i + 1) * 1000 / CLIP['fps'])
            durations.append(target - elapsed)
            elapsed = target
        images[0].save(
            out_path, 'WEBP', save_all=True, append_images=images[1:],
            duration=durations, loop=0, quality=CLIP['quality'], method=4,
            minimize_size=True)
        print(f'{out_path.name}: {images[0].size[0]}x{images[0].size[1]}, '
              f'{len(images)} frames, {out_path.stat().st_size} bytes')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_still(ffmpeg, pv_path, out_path):
    tmp = Path(tempfile.mkdtemp(prefix='moh-frieren-still-'))
    try:
        frame = tmp / 'still.png'
        subprocess.run([
            ffmpeg, '-y', '-hide_banner', '-loglevel', 'error',
            '-ss', str(VALLEY['time']), '-i', str(pv_path),
            '-frames:v', '1', str(frame),
        ], check=True)
        img = Image.open(frame).resize((VALLEY['width'], VALLEY['height']), Image.LANCZOS)
        save_webp(img, out_path, VALLEY['radius'], VALLEY['quality'])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ffmpeg = find_ffmpeg()
    src = source_dir()
    OUT.mkdir(parents=True, exist_ok=True)

    kv_path = fetch_source(src, 'kv9.jpg')
    with Image.open(kv_path) as kv:
        poster = kv.convert('RGB').resize((POSTER['width'], POSTER['height']), Image.LANCZOS)
    save_webp(poster, OUT / 'key-visual.webp', POSTER['radius'], POSTER['quality'])

    op_path = fetch_source(src, 'op.mp4')
    build_clip(ffmpeg, op_path, OUT / 'clip-moonweed.webp')

    pv_path = fetch_source(src, 'pv2.mp4')
    build_still(ffmpeg, pv_path, OUT / 'valley.webp')


if __name__ == '__main__':
    main()
