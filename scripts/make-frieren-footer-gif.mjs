// Rebuilds the narrow Frieren footer GIFs from the narrow footer SVGs.
// The narrow GIFs are the mobile fallback because GitHub Mobile does not play
// SMIL SVG animation. The mid and wide desktop versions stay as SVG.
//
// Usage (from the repository root):
//   npm install --no-save --no-package-lock playwright-core
//   node scripts/make-frieren-footer-gif.mjs
//
// Requirements:
//   - Node.js 20+
//   - Google Chrome or Chromium (set CHROME_PATH if it is not found)
//   - ffmpeg on PATH (or set FFMPEG=/path/to/ffmpeg)
//   - gifsicle on PATH (optional, set GIFSICLE=/path/to/gifsicle). When it is
//     present the GIF gets a small lossy pass that trims about 10% of bytes.
//
// The settings are fixed so a rebuild matches the committed files:
// 2x resolution (680x260), 16 second loop, 10 fps and a 96-colour palette.
// The palette is kept small because the narrow footer has soft gradients and
// the GIF is stored as full frames; 96 colours look smooth and keep the file
// close to the size of the Chainsaw Man footer GIF.
// Every SMIL duration is set to the loop length, so the GIF loops cleanly.
// Frames are drawn on the theme background, then that exact background colour
// is made transparent, so the footer blends with the page in dark and light
// mode on the Web and in the GitHub mobile app.

import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ASSETS = path.join(ROOT, 'assets', 'frieren');

const WIDTH = 340;
const HEIGHT = 130;
const SCALE = 2;
const LOOP_SECONDS = 16;
const FPS = 10;
const PALETTE_COLORS = 96;
const LOSSY = 20;
const THEMES = [
  { name: 'dark', background: '#0d1117' },
  { name: 'light', background: '#ffffff' },
];

function findFfmpeg() {
  for (const candidate of [process.env.FFMPEG, 'ffmpeg'].filter(Boolean)) {
    const result = spawnSync(candidate, ['-version'], { stdio: 'ignore' });
    if (!result.error && result.status === 0) return candidate;
  }
  throw new Error('ffmpeg was not found. Install ffmpeg or set FFMPEG=/path/to/ffmpeg.');
}

function runFfmpeg(ffmpeg, args) {
  const result = spawnSync(ffmpeg, args, { encoding: 'utf8' });
  if (result.status !== 0) {
    throw new Error(`ffmpeg failed: ${(result.stderr || result.stdout || '').trim()}`);
  }
}

function findGifsicle() {
  for (const candidate of [process.env.GIFSICLE, 'gifsicle'].filter(Boolean)) {
    const result = spawnSync(candidate, ['--version'], { stdio: 'ignore' });
    if (!result.error && result.status === 0) return candidate;
  }
  return null;
}

async function main() {
  let chromium;
  try {
    ({ chromium } = require('playwright-core'));
  } catch {
    throw new Error('playwright-core is not installed. Run: npm install --no-save --no-package-lock playwright-core');
  }
  const ffmpeg = findFfmpeg();
  const gifsicle = findGifsicle();
  if (!gifsicle) console.log('gifsicle not found; keeping the ffmpeg GIF as is');
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'moh-frieren-footer-gif-'));
  let browser;
  try {
    const launchOptions = {
      headless: true,
      args: ['--no-sandbox', '--force-color-profile=srgb'],
    };
    if (process.env.CHROME_PATH) launchOptions.executablePath = process.env.CHROME_PATH;
    else launchOptions.channel = 'chrome';
    try {
      browser = await chromium.launch(launchOptions);
    } catch (error) {
      throw new Error(`Could not start Chrome. Install Google Chrome or set CHROME_PATH. ${error.message}`);
    }

    for (const theme of THEMES) {
      const svgPath = path.join(ASSETS, `footer-${theme.name}-narrow.svg`);
      if (!fs.existsSync(svgPath)) throw new Error(`Missing SVG: ${svgPath}`);
      const source = fs.readFileSync(svgPath, 'utf8');
      if (!/<animate(?:Transform|Motion)?\b/.test(source)) {
        throw new Error(`No SMIL animations found in ${svgPath}`);
      }
      const svg = source.replace(/dur="[^"]+"/g, `dur="${LOOP_SECONDS}s"`);
      const framesDir = path.join(tmp, `frames-${theme.name}`);
      fs.mkdirSync(framesDir, { recursive: true });

      const html = `<!doctype html>
<html>
<head>
<style>
  html, body { margin: 0; padding: 0; background: ${theme.background}; overflow: hidden; }
  svg { display: block; width: ${WIDTH}px; height: ${HEIGHT}px; }
</style>
</head>
<body>${svg}</body>
</html>`;

      const context = await browser.newContext({
        viewport: { width: WIDTH, height: HEIGHT },
        deviceScaleFactor: SCALE,
      });
      const page = await context.newPage();
      await page.setContent(html, { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);
      await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      await page.waitForTimeout(100);

      const frameCount = Math.round(LOOP_SECONDS * FPS);
      for (let i = 0; i < frameCount; i += 1) {
        const time = i / FPS;
        await page.evaluate((t) => {
          const root = document.querySelector('svg');
          root.pauseAnimations();
          root.setCurrentTime(t);
          for (const animation of document.getAnimations()) {
            animation.pause();
            animation.currentTime = t * 1000;
          }
        }, time);
        await page.screenshot({
          path: path.join(framesDir, `frame-${String(i).padStart(4, '0')}.png`),
        });
      }
      await context.close();

      const output = path.join(tmp, `footer-${theme.name}-narrow.gif`);
      const keyColor = `0x${theme.background.slice(1)}`;
      runFfmpeg(ffmpeg, [
        '-hide_banner',
        '-loglevel',
        'error',
        '-y',
        '-framerate',
        String(FPS),
        '-i',
        path.join(framesDir, 'frame-%04d.png'),
        '-filter_complex',
        `[0:v]split[a][b];[a]palettegen=max_colors=${PALETTE_COLORS}:reserve_transparent=1:stats_mode=diff[p];[b]colorkey=${keyColor}:0.01:0.0[k];[k][p]paletteuse=dither=none:diff_mode=rectangle:alpha_threshold=128`,
        '-loop',
        '0',
        output,
      ]);

      if (gifsicle) {
        const optimized = path.join(tmp, `footer-${theme.name}-narrow-opt.gif`);
        const result = spawnSync(gifsicle, ['-O3', `--lossy=${LOSSY}`, output, '-o', optimized], { encoding: 'utf8' });
        if (result.status === 0 && fs.existsSync(optimized)) {
          fs.copyFileSync(optimized, output);
        } else {
          console.log(`gifsicle pass skipped for ${theme.name}: ${(result.stderr || '').trim()}`);
        }
      }

      const header = fs.readFileSync(output).subarray(0, 10);
      if (!['GIF87a', 'GIF89a'].includes(header.subarray(0, 6).toString('ascii'))) {
        throw new Error(`ffmpeg did not write a valid GIF for ${theme.name}`);
      }
      const width = header.readUInt16LE(6);
      const height = header.readUInt16LE(8);
      if (width !== WIDTH * SCALE || height !== HEIGHT * SCALE) {
        throw new Error(`Unexpected GIF size for ${theme.name}: ${width}x${height}`);
      }
      const destination = path.join(ASSETS, `footer-${theme.name}-narrow.gif`);
      fs.copyFileSync(output, destination);
      console.log(
        `footer-${theme.name}-narrow.gif: ${width}x${height}, ${fs.statSync(destination).size} bytes, ${frameCount} frames`
      );
    }
  } finally {
    if (browser) await browser.close().catch(() => {});
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

main().catch((error) => {
  console.error(error.message || error);
  process.exit(1);
});
