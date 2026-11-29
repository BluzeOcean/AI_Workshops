// Run the See-Through decomposition on one image.
//
// Wraps inference/scripts/inference_psd.py with the local checkpoints and the
// working directory the script needs (it resolves common/ and annotators/
// relative to the repo root).
//
// Usage:
//   node decompose.mjs --workspace <workspace> --src <image.png> --out-dir <dir>
//                      [--seed 42] [--resolution 1280] [--group-offload]
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const flag = (name) => args.includes('--' + name);

const workspace = path.resolve(opt('workspace', process.cwd()));
const repo = path.resolve(opt('see-through',
  process.env.SEE_THROUGH_HOME
    ?? path.join(workspace, 'tools', 'see-through')));
const src = path.resolve(opt('src'));
const outDir = path.resolve(opt('out-dir', path.join(workspace, 'psd')));
const seed = opt('seed', '42');
const resolution = opt('resolution', '1280');

if (!fs.existsSync(src)) {
  console.error(`source image not found: ${src}`);
  process.exit(2);
}
const py = path.join(repo, '.venv', 'Scripts', 'python.exe');
const pyUnix = path.join(repo, '.venv', 'bin', 'python');
const python = fs.existsSync(py) ? py : (fs.existsSync(pyUnix) ? pyUnix : 'python');

const models = path.join(repo, 'models');
const cmd = [
  python, 'inference/scripts/inference_psd.py',
  '--srcp', src,
  '--save_to_psd',
  '--save_dir', outDir,
  '--seed', seed,
  '--resolution', resolution,
  '--repo_id_layerdiff', path.join(models, 'seethroughv0.0.2_layerdiff3d'),
  '--repo_id_depth', path.join(models, 'seethroughv0.0.1_marigold'),
];
if (flag('group-offload')) cmd.push('--group_offload');

fs.mkdirSync(outDir, { recursive: true });
console.log(`$ ${cmd.join(' ')}`);
const env = { ...process.env, HF_HUB_OFFLINE: '1' };
execFileSync(cmd[0], cmd.slice(1), { cwd: repo, stdio: 'inherit', env });

const stem = path.basename(src, path.extname(src));
const psd = path.join(outDir, `${stem}.psd`);
console.log(`\nPSD: ${fs.existsSync(psd) ? psd : 'NOT FOUND (' + psd + ')'}`);
console.log(`Next: python export_layers.py ${psd} ${path.join(outDir, 'layers_preview')}`);
