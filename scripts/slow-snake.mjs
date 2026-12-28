// Slows the animated contribution snake so a full loop is easy to follow.
// Usage: node scripts/slow-snake.mjs
// Reads dist/snake-{dark,light}.svg (Chainsaw Man colours) and, when present,
// dist/snake-frieren-{dark,light}.svg (Frieren colours).
import { access, readFile, writeFile } from 'node:fs/promises';

const FACTOR = 2;
const files = ['dist/snake-dark.svg', 'dist/snake-light.svg'];
for (const extra of ['dist/snake-frieren-dark.svg', 'dist/snake-frieren-light.svg']) {
  try {
    await access(extra);
    files.push(extra);
  } catch {
    // The Frieren snake files are optional for local runs.
  }
}
let total = 0;

for (const file of files) {
  const svg = await readFile(file, 'utf8');
  let count = 0;
  const slowed = svg.replace(/(\d+(?:\.\d+)?)ms/g, (match, ms) => {
    count += 1;
    return `${Math.round(Number(ms) * FACTOR)}ms`;
  });
  if (count === 0) throw new Error(`No animation timing found in ${file}`);
  await writeFile(file, slowed);
  total += count;
  console.log(`${file}: ${count} timing values x${FACTOR}`);
}
console.log(`Slowed ${total} timing values.`);
