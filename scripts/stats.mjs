// Builds two language stat cards for the profile README.
// All colours stay in the red, black and cream palette.
// Usage: node scripts/stats.mjs            (writes ../assets/stats/)
//        node scripts/stats.mjs <outDir>   (writes to another folder)

import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const USER = 'Moh23rd';
const OUT_DIR = process.argv[2] || path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'assets', 'stats');

const C = {
  bg: '#0D0D0D',
  border: '#4A0A0F',
  red: '#FF3B30',
  cream: '#F2E9E4',
  muted: '#A89690',
  track: '#1C1415',
};
// Red, cream, deep red, light red, maroon. Never green, yellow or teal.
const PALETTE = ['#E11D2E', '#F2E9E4', '#9B1C26', '#FF6B5C', '#5A0D15'];
const SANS = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif";
const MONO = "Consolas, 'DejaVu Sans Mono', 'Courier New', monospace";

const headers = {
  Accept: 'application/vnd.github+json',
  'User-Agent': 'moh23rd-profile-stats',
};
if (process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`;

async function getJson(url) {
  const res = await fetch(url, { headers });
  if (!res.ok) throw new Error(`${res.status} ${url}`);
  return res.json();
}

function escapeXml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// Share list -> whole percentages that add up to 100.
function toPercentages(values) {
  const total = values.reduce((sum, v) => sum + v, 0) || 1;
  const raw = values.map((v) => (v / total) * 100);
  const floors = raw.map(Math.floor);
  let left = 100 - floors.reduce((sum, v) => sum + v, 0);
  const order = raw
    .map((v, i) => ({ i, frac: v - Math.floor(v) }))
    .sort((a, b) => b.frac - a.frac);
  for (let k = 0; k < order.length && left > 0; k++, left--) floors[order[k].i] += 1;
  return { total, percents: floors };
}

function formatBytes(bytes) {
  if (bytes >= 1e6) return `${(bytes / 1e6).toFixed(1)} MB`;
  if (bytes >= 1e3) return `${(bytes / 1e3).toFixed(1)} kB`;
  return `${bytes} B`;
}

function renderCard({ title, meta, aria, rows }) {
  const W = 520;
  const H = 200;
  const barX = 22;
  const barY = 64;
  const barW = W - barX * 2;
  const barH = 20;
  const total = rows.reduce((sum, r) => sum + r.value, 0) || 1;

  let cursor = barX;
  const segments = rows.map((row, i) => {
    const last = i === rows.length - 1;
    const width = last ? barX + barW - cursor : Math.round((row.value / total) * barW);
    const rect = `<rect x="${cursor.toFixed(1)}" y="${barY}" width="${width}" height="${barH}" fill="${row.color}"/>`;
    cursor += width;
    return rect;
  });

  const perCol = Math.ceil(rows.length / 2);
  const colX = [22, 270];
  const rowY = [116, 142, 168];
  const legend = rows
    .map((row, i) => {
      const col = i < perCol ? 0 : 1;
      const line = i < perCol ? i : i - perCol;
      const x = colX[col];
      const y = rowY[line];
      const right = x + 228;
      return [
        `<rect x="${x}" y="${y - 10}" width="10" height="10" rx="2" fill="${row.color}"/>`,
        `<text x="${x + 18}" y="${y}" font-family="${SANS}" font-size="13.5" fill="${C.cream}">${escapeXml(row.name)}</text>`,
        `<text x="${right}" y="${y}" text-anchor="end" font-family="${MONO}" font-size="12.5" fill="${C.muted}">${row.percent}%</text>`,
      ].join('');
    })
    .join('');

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${escapeXml(aria)}">
  <defs>
    <clipPath id="bar"><rect x="${barX}" y="${barY}" width="${barW}" height="${barH}" rx="6"/></clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="${W - 1}" height="${H - 1}" rx="14" fill="${C.bg}" stroke="${C.border}"/>
  <rect x="22" y="21" width="4" height="17" fill="${C.red}"/>
  <text x="34" y="35" font-family="${SANS}" font-size="14.5" font-weight="700" letter-spacing="1.3" fill="${C.red}">${escapeXml(title)}</text>
  <text x="${W - 22}" y="34" text-anchor="end" font-family="${MONO}" font-size="10.5" letter-spacing="1.2" fill="${C.muted}">${escapeXml(meta)}</text>
  <line x1="22" y1="50" x2="${W - 22}" y2="50" stroke="${C.border}"/>
  <rect x="${barX}" y="${barY}" width="${barW}" height="${barH}" rx="6" fill="${C.track}"/>
  <g clip-path="url(#bar)">${segments.join('')}</g>
  ${legend}
</svg>
`;
}

function buildRows(entries, maxRows) {
  const sorted = [...entries].sort((a, b) => b.value - a.value || a.name.localeCompare(b.name));
  const top = sorted.slice(0, maxRows);
  const rest = sorted.slice(maxRows);
  if (rest.length) {
    top.push({ name: 'Other', value: rest.reduce((sum, r) => sum + r.value, 0) });
  }
  const { total, percents } = toPercentages(top.map((r) => r.value));
  return {
    total,
    rows: top.map((row, i) => ({ ...row, color: PALETTE[i % PALETTE.length], percent: percents[i] })),
  };
}

async function main() {
  const repos = await getJson(`https://api.github.com/users/${USER}/repos?per_page=100&type=owner`);
  const owned = repos.filter((repo) => !repo.fork && !repo.archived);

  // Primary language of each repo.
  const repoCounts = new Map();
  for (const repo of owned) {
    if (!repo.language) continue;
    repoCounts.set(repo.language, (repoCounts.get(repo.language) || 0) + 1);
  }

  // Code bytes per language across all owned repos.
  const byteCounts = new Map();
  for (const repo of owned) {
    const langs = await getJson(`https://api.github.com/repos/${USER}/${repo.name}/languages`);
    for (const [name, bytes] of Object.entries(langs)) {
      byteCounts.set(name, (byteCounts.get(name) || 0) + bytes);
    }
  }

  const repoCard = buildRows(
    [...repoCounts].map(([name, value]) => ({ name, value })),
    5,
  );
  const codeCard = buildRows(
    [...byteCounts].map(([name, value]) => ({ name, value })),
    4,
  );

  const repoCount = repoCard.rows.reduce((sum, r) => sum + r.value, 0);
  const reposSvg = renderCard({
    title: 'REPOSITORIES BY LANGUAGE',
    meta: `${repoCount} REPOS`,
    aria: 'Repositories by primary language',
    rows: repoCard.rows,
  });
  const codeSvg = renderCard({
    title: 'TOP LANGUAGES BY CODE',
    meta: formatBytes(codeCard.total),
    aria: 'Top languages by code size',
    rows: codeCard.rows,
  });

  await mkdir(OUT_DIR, { recursive: true });
  await writeFile(path.join(OUT_DIR, 'repos-by-language.svg'), reposSvg);
  await writeFile(path.join(OUT_DIR, 'code-by-language.svg'), codeSvg);

  console.log('Repositories:', repoCard.rows.map((r) => `${r.name} ${r.percent}%`).join(', '));
  console.log('Code:', codeCard.rows.map((r) => `${r.name} ${r.percent}%`).join(', '));
  console.log('Wrote cards to', OUT_DIR);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
