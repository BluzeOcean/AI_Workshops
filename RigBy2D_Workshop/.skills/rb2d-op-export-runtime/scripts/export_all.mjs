// Export a Rigby2D project for a runtime, and render a preview video.
//
//   1. skeleton JSON + a packed texture atlas + the page image
//   2. the binary .skel (skeleton JSON 4.3)
//   3. a sprite sheet of the animation
//   4. an MP4 preview of the animation
//
// Usage:
//   node export_all.mjs --rigby <checkout> --project <file.rigby> --out <dir>
//                       [--name anime_girl] [--animation idle]
//                       [--fps 30] [--width 640] [--height 1120]
//                       [--background "#eef0f4"] [--scale 0.5] [--skip-render]
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const flag = (name) => args.includes('--' + name);

const rigby = path.resolve(opt('rigby', process.env.RIGBY2D_HOME
  || path.join(process.cwd(), '..', '..', '..', 'tools', 'rigby2d')));
const projectPath = path.resolve(opt('project'));
const outDir = path.resolve(opt('out', './exports'));
const name = opt('name', 'anime_girl');
const animation = opt('animation', 'idle');
const cli = path.join(rigby, 'bin', 'rigby.js');

fs.mkdirSync(outDir, { recursive: true });

function rigbyCli(cmdArgs, label) {
  console.log(`\n--- ${label} ---`);
  const out = execFileSync('node', [cli, ...cmdArgs], { encoding: 'utf8' });
  try { console.log(JSON.stringify(JSON.parse(out), null, 2).slice(0, 1500)); }
  catch { console.log(out.slice(0, 800)); }
  return out;
}

// ---- 1. the skeleton JSON, its atlas and the page -------------------------
rigbyCli(['export', projectPath, '--out', path.join(outDir, `${name}.json`), '--force', '--json'],
  'skeleton JSON + atlas + page');

// ---- 2. the binary skeleton ----------------------------------------------
rigbyCli(['convert', projectPath, path.join(outDir, `${name}.skel`), '--json'], 'binary .skel');

// ---- 3. the sprite sheet --------------------------------------------------
rigbyCli(['export', projectPath, '--format', 'spritesheet',
  '--out', path.join(outDir, 'sprite_sheet'),
  '--animation', animation, '--fps', opt('fps', '30'), '--scale', opt('scale', '0.5'),
  '--force', '--json'], 'sprite sheet');

// ---- 4. the preview video --------------------------------------------------
if (!flag('--skip-render')) {
  rigbyCli(['render', projectPath, '--animation', animation,
    '--out', path.join(outDir, 'idle_preview.mp4'),
    '--width', opt('width', '640'), '--height', opt('height', '1120'),
    '--fps', opt('fps', '30'), '--background', opt('background', '#eef0f4'),
    '--engine', 'chromium', '--quality', 'high', '--force', '--json'], 'preview video');
}

console.log('\n--- exports ---');
for (const f of fs.readdirSync(outDir, { withFileTypes: true })) {
  if (f.isDirectory()) {
    const sub = fs.readdirSync(path.join(outDir, f.name));
    console.log(`  ${f.name}/  (${sub.length} files)`);
  } else {
    console.log(`  ${f.name}  ${(fs.statSync(path.join(outDir, f.name)).size / 1024).toFixed(0)} KB`);
  }
}
