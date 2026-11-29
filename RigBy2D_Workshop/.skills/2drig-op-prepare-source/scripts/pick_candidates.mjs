// Generate candidate character illustrations with the mmx CLI and rank them
// against the quality gates.
//
// The prompts and the seeds are written verbatim to <out>/prompts.md: a
// measurement whose wording is not recorded cannot be reproduced.
//
// Usage:
//   node pick_candidates.mjs --prompt "..." [--prompt "..."] [--seeds 7,11,23]
//                            --out <dir> [--width 1024] [--height 1536]
//                            [--name cand] [--mmx <path to mmx.cmd>]
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const all = (name) => args.reduce((acc, a, i) => (a === '--' + name ? [...acc, args[i + 1]] : acc), []);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const prompts = all('prompt');
const seeds = (opt('seeds', '7,11,23')).split(',').map((s) => s.trim()).filter(Boolean);
const out = path.resolve(opt('out', './candidates'));
const width = parseInt(opt('width', '1024'), 10);
const height = parseInt(opt('height', '1536'), 10);
const name = opt('name', 'cand');
const mmx = opt('mmx', 'C:/Users/Bluze/AppData/Roaming/npm/mmx.cmd');

if (!prompts.length) {
  console.error('at least one --prompt is required');
  process.exit(2);
}

fs.mkdirSync(out, { recursive: true });

// The log is the durable record of what was asked for.
const log = [
  '# Character source candidates — prompt log (verbatim)',
  '',
  `Model: image-01 (mmx image generate)`,
  `Size: ${width} x ${height}`,
  '',
];
prompts.forEach((p, i) => {
  log.push(`## Phrasing ${String.fromCharCode(65 + i)}`);
  log.push('```');
  log.push(p);
  log.push('```');
  log.push(`Seeds: ${seeds.join(', ')}`);
  log.push('');
});
fs.writeFileSync(path.join(out, 'prompts.md'), log.join('\n'));

const made = [];
for (const [pi, prompt] of prompts.entries()) {
  const tag = String.fromCharCode(65 + pi);
  for (const seed of seeds) {
    const prefix = `${name}_${tag}_s${seed}`;
    console.log(`generating ${prefix} ...`);
    try {
      execFileSync(mmx, [
        'image', 'generate', '--prompt', prompt,
        '--width', String(width), '--height', String(height),
        '--seed', seed,
        '--quiet', '--output', 'json', '--non-interactive',
        '--out-dir', out, '--out-prefix', prefix,
      ], { stdio: ['ignore', 'pipe', 'pipe'] });
      made.push(prefix);
    } catch (e) {
      console.error(`  ${prefix} failed: ${(e.stderr || '').toString().slice(0, 400)}`);
    }
  }
}

console.log(`\n${made.length} candidate(s) in ${out}`);
console.log('Next: python qc_character.py ' + out + ' --sheet ' + path.join(out, 'contact_sheet.jpg'));
