// Prove that an animation loops seamlessly.
//
// Two independent checks:
//
//   1. the pose at t = 0 and at t = duration must be identical for every
//      bone -- this is the mathematical property that makes the loop close;
//   2. optionally, render the frames and compare the first and the last
//      pixel by pixel -- this is what the viewer actually shows.
//
// Usage:
//   node verify_loop.mjs --rigby <checkout> --project <file.rigby>
//                        [--animation idle] [--render] [--frames <dir>]
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

import { decodePng } from '../../lib/png.mjs';
import { loadRigby } from '../../lib/rigby-core.mjs';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const flag = (name) => args.includes('--' + name);

const rigby = path.resolve(opt('rigby', process.env.RIGBY2D_HOME
  || path.join(process.cwd(), '..', '..', '..', 'tools', 'rigby2d')));
const projectPath = path.resolve(opt('project'));
const animation = opt('animation', 'idle');
const cli = path.join(rigby, 'bin', 'rigby.js');

const R = await loadRigby(opt('rigby'));

// ---- 1. the pose check ---------------------------------------------------
// The CLI reads a pose at a time; loadProject only reads the setup pose.
function poseJson(time) {
  const out = execFileSync('node', [cli, 'pose', projectPath, '--animation', animation,
    '--time', String(time), '--json'], { encoding: 'utf8' });
  return JSON.parse(out);
}

const a = poseJson(0);
// The clip's own duration, not a guess.
const animInfo = JSON.parse(execFileSync('node', [cli, 'animation', projectPath, animation, '--json'],
  { encoding: 'utf8' }));
const duration = animInfo.duration;
const b = poseJson(duration);

const flat = (o) => Object.fromEntries(
  (o.bones ?? []).filter((x) => x && typeof x === 'object' && 'x' in x)
    .map((x) => [x.name, [x.x, x.y, x.rotation ?? 0]]));

const fa = flat(a);
const fb = flat(b);
const differing = Object.keys(fa).filter((k) => JSON.stringify(fa[k]) !== JSON.stringify(fb[k]));

console.log(`animation "${animation}"  duration ${duration}s`);
console.log(`bones compared: ${Object.keys(fa).length}`);
console.log(`bones differing between t=0 and t=${duration}: ${differing.length}`);
for (const k of differing.slice(0, 10)) console.log(`   ${k}: ${JSON.stringify(fa[k])} vs ${JSON.stringify(fb[k])}`);
console.log(`bounds identical: ${JSON.stringify(a.bounds) === JSON.stringify(b.bounds)}`);

// ---- 2. the pixel check --------------------------------------------------
if (flag('--render')) {
  const framesDir = path.resolve(opt('frames', './_loop_frames'));
  fs.rmSync(framesDir, { recursive: true, force: true });
  fs.mkdirSync(framesDir, { recursive: true });
  console.log(`\nrendering the frames to ${framesDir} ...`);
  execFileSync('node', [cli, 'render', projectPath, '--animation', animation,
    '--out', framesDir + path.sep, '--format', 'png', '--engine', 'chromium', '--force'],
  { stdio: 'inherit' });

  const files = fs.readdirSync(framesDir).filter((f) => f.endsWith('.png')).sort();
  if (files.length < 2) { console.log('not enough frames to compare'); process.exit(1); }
  const first = decodePng(new Uint8Array(fs.readFileSync(path.join(framesDir, files[0]))));
  const last = decodePng(new Uint8Array(fs.readFileSync(path.join(framesDir, files[files.length - 1]))));
  let maxDiff = 0;
  let over2 = 0;
  let sum = 0;
  for (let i = 0; i < first.data.length; i += 4) {
    for (let c = 0; c < 3; c++) {
      const d = Math.abs(first.data[i + c] - last.data[i + c]);
      if (d > maxDiff) maxDiff = d;
      if (d > 2) over2++;
      sum += d;
    }
  }
  const samples = first.data.length / 4 * 3;
  console.log(`\nframes: ${files.length}`);
  console.log(`frame 0 vs frame ${files.length - 1}: max channel diff ${maxDiff}, mean ${(sum / samples).toFixed(4)}, channels off by >2: ${over2}`);
}

const ok = differing.length === 0;
console.log(ok ? '\nLOOP OK: the pose at the end equals the pose at the start.' : '\nLOOP BROKEN');
process.exit(ok ? 0 : 1);
