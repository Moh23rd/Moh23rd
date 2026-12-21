// Builds the language stat cards for the profile README.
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

// Large card layout, used for the single cards and the side-by-side pair.
const WIDE = {
  W: 520,
  H: 200,
  pad: 22,
  accentY: 21,
  accentH: 17,
  accentW: 4,
  titleX: 34,
  titleY: 35,
  titleFs: 14.5,
  titleLs: 1.3,
  metaY: 34,
  metaFs: 10.5,
  metaLs: 1.2,
  lineY: 50,
  barY: 64,
  barH: 20,
  barRx: 6,
  colGap: 20,
  rowY: [116, 142, 168],
  rowTop: 10,
  nameFs: 13.5,
  pctFs: 12.5,
  square: 10,
};

// Compact layouts for the stacked pairs on tablets and phones.
const MID = {
  W: 500,
  H: 138,
  pad: 16,
  accentY: 16,
  accentH: 15,
  accentW: 4,
  titleX: 29,
  titleY: 28,
  titleFs: 14,
  titleLs: 1.1,
  metaY: 27,
  metaFs: 10.5,
  metaLs: 1.0,
  lineY: 38,
  barY: 48,
  barH: 14,
  barRx: 5,
  colGap: 16,
  rowY: [83, 104, 125],
  rowTop: 10,
  nameFs: 13.5,
  pctFs: 12,
  square: 10,
};

const NARROW = {
  W: 300,
  H: 116,
  pad: 12,
  accentY: 12,
  accentH: 13,
  accentW: 4,
  titleX: 24,
  titleY: 23,
  titleFs: 12,
  titleLs: 0.7,
  metaY: 22,
  metaFs: 8.5,
  metaLs: 0.7,
  lineY: 33,
  barY: 42,
  barH: 11,
  barRx: 5,
  colGap: 10,
  rowY: [71, 88, 105],
  rowTop: 9,
  nameFs: 12.5,
  pctFs: 10.5,
  square: 9,
};

// One card drawn at (ox, oy) inside a parent SVG. Layouts:
// wide -> 520x200 card, compact -> the MID or NARROW card.
function cardMarkup({ title, meta, rows, layout: L, ox = 0, oy = 0, clipId = 'bar', wide = true }) {
  const W = L.W;
  const H = L.H;
  const barX = L.pad;
  const barY = L.barY;
  const barW = W - L.pad * 2;
  const total = rows.reduce((sum, r) => sum + r.value, 0) || 1;

  let cursor = barX;
  const segments = rows.map((row, i) => {
    const last = i === rows.length - 1;
    const width = last ? barX + barW - cursor : Math.round((row.value / total) * barW);
    const rect = `<rect x="${(ox + cursor).toFixed(1)}" y="${oy + barY}" width="${width}" height="${L.barH}" fill="${row.color}"/>`;
    cursor += width;
    return rect;
  });

  const perCol = Math.ceil(rows.length / 2);
  const colW = (barW - L.colGap) / 2;
  const legend = rows
    .map((row, i) => {
      const col = i < perCol ? 0 : 1;
      const line = i < perCol ? i : i - perCol;
      const x = L.pad + col * (colW + L.colGap);
      const y = L.rowY[line];
      const right = x + colW;
      return [
        `<rect x="${ox + x}" y="${oy + y - L.rowTop}" width="${L.square}" height="${L.square}" rx="2" fill="${row.color}"/>`,
        `<text x="${ox + x + L.square + 7}" y="${oy + y}" font-family="${SANS}" font-size="${L.nameFs}" fill="${C.cream}">${escapeXml(row.name)}</text>`,
        `<text x="${ox + right}" y="${oy + y}" text-anchor="end" font-family="${MONO}" font-size="${L.pctFs}" fill="${C.muted}">${row.percent}%</text>`,
      ].join('');
    })
    .join('');

  const radius = wide ? 14 : 12;
  return [
    `<rect x="${ox + 0.5}" y="${oy + 0.5}" width="${W - 1}" height="${H - 1}" rx="${radius}" fill="${C.bg}" stroke="${C.border}"/>`,
    `<rect x="${ox + L.pad}" y="${oy + L.accentY}" width="${L.accentW}" height="${L.accentH}" fill="${C.red}"/>`,
    `<text x="${ox + L.titleX}" y="${oy + L.titleY}" font-family="${SANS}" font-size="${L.titleFs}" font-weight="700" letter-spacing="${L.titleLs}" fill="${C.red}">${escapeXml(title)}</text>`,
    `<text x="${ox + W - L.pad}" y="${oy + L.metaY}" text-anchor="end" font-family="${MONO}" font-size="${L.metaFs}" letter-spacing="${L.metaLs}" fill="${C.muted}">${escapeXml(meta)}</text>`,
    `<line x1="${ox + L.pad}" y1="${oy + L.lineY}" x2="${ox + W - L.pad}" y2="${oy + L.lineY}" stroke="${C.border}"/>`,
    `<rect x="${ox + barX}" y="${oy + barY}" width="${barW}" height="${L.barH}" rx="${L.barRx}" fill="${C.track}"/>`,
    `<g clip-path="url(#${clipId})">${segments.join('')}</g>`,
    legend,
  ].join('');
}

function clipMarkup({ layout: L, ox = 0, oy = 0, clipId = 'bar' }) {
  const barX = L.pad;
  const barW = L.W - L.pad * 2;
  return `<clipPath id="${clipId}"><rect x="${ox + barX}" y="${oy + L.barY}" width="${barW}" height="${L.barH}" rx="${L.barRx}"/></clipPath>`;
}

function renderCard(params) {
  const { title, meta, aria, rows } = params;
  const body = cardMarkup({ ...params, layout: WIDE });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${WIDE.W}" height="${WIDE.H}" viewBox="0 0 ${WIDE.W} ${WIDE.H}" role="img" aria-label="${escapeXml(aria)}">
  <defs>
    ${clipMarkup({ layout: WIDE, clipId: 'bar' })}
  </defs>
  <g>${body}</g>
</svg>
`;
}

function renderCombined({ W, H, aria, cards }) {
  const defs = cards.map((card) => clipMarkup({ layout: card.layout, ox: card.ox, oy: card.oy, clipId: card.clipId })).join('\n    ');
  const groups = cards
    .map(
      (card) =>
        `<g>${cardMarkup({
          title: card.title,
          meta: card.meta,
          rows: card.rows,
          layout: card.layout,
          ox: card.ox,
          oy: card.oy,
          clipId: card.clipId,
          wide: card.layout === WIDE,
        })}</g>`
    )
    .join('\n  ');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${escapeXml(aria)}">
  <defs>
    ${defs}
  </defs>
  ${groups}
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
  const reposInfo = {
    title: 'REPOSITORIES BY LANGUAGE',
    meta: `${repoCount} REPOS`,
    aria: 'Repositories by primary language',
    rows: repoCard.rows,
  };
  const codeInfo = {
    title: 'TOP LANGUAGES BY CODE',
    meta: formatBytes(codeCard.total),
    aria: 'Top languages by code size',
    rows: codeCard.rows,
  };
  const reposSvg = renderCard(reposInfo);
  const codeSvg = renderCard(codeInfo);

  // Side-by-side pair for wide screens.
  const wideGap = 20;
  const wideW = WIDE.W * 2 + wideGap;
  const wideSvg = renderCombined({
    W: wideW,
    H: WIDE.H,
    aria: 'Language stats: repositories by language and top languages by code',
    cards: [
      { ...reposInfo, layout: WIDE, ox: 0, oy: 0, clipId: 'cards-wide-repos' },
      { ...codeInfo, layout: WIDE, ox: WIDE.W + wideGap, oy: 0, clipId: 'cards-wide-code' },
    ],
  });

  // Stacked pair for tablets (two 500px cards).
  const midGap = 14;
  const midSvg = renderCombined({
    W: MID.W,
    H: MID.H * 2 + midGap,
    aria: 'Language stats: repositories by language and top languages by code',
    cards: [
      { ...reposInfo, layout: MID, ox: 0, oy: 0, clipId: 'cards-mid-repos' },
      { ...codeInfo, layout: MID, ox: 0, oy: MID.H + midGap, clipId: 'cards-mid-code' },
    ],
  });

  // Stacked pair for phones (two 300px cards).
  const narrowGap = 10;
  const narrowSvg = renderCombined({
    W: NARROW.W,
    H: NARROW.H * 2 + narrowGap,
    aria: 'Language stats: repositories by language and top languages by code',
    cards: [
      { ...reposInfo, layout: NARROW, ox: 0, oy: 0, clipId: 'cards-narrow-repos' },
      { ...codeInfo, layout: NARROW, ox: 0, oy: NARROW.H + narrowGap, clipId: 'cards-narrow-code' },
    ],
  });

  await mkdir(OUT_DIR, { recursive: true });
  await writeFile(path.join(OUT_DIR, 'repos-by-language.svg'), reposSvg);
  await writeFile(path.join(OUT_DIR, 'code-by-language.svg'), codeSvg);
  await writeFile(path.join(OUT_DIR, 'language-cards-wide.svg'), wideSvg);
  await writeFile(path.join(OUT_DIR, 'language-cards-mid.svg'), midSvg);
  await writeFile(path.join(OUT_DIR, 'language-cards-narrow.svg'), narrowSvg);

  console.log('Repositories:', repoCard.rows.map((r) => `${r.name} ${r.percent}%`).join(', '));
  console.log('Code:', codeCard.rows.map((r) => `${r.name} ${r.percent}%`).join(', '));
  console.log('Wrote cards to', OUT_DIR);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
