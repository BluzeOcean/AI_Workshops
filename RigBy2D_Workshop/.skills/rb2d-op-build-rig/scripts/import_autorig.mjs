// Import a layered PSD into Rigby2D and run AutoRig on it.
//
// AutoRig identifies each layer's body part from its name or its position.
// The roles and sides maps correct those guesses: the layer named "handwear-r"
// is not obviously an arm, and a layer called "topwear" is not obviously a
// torso.
//
// Usage:
//   node import_autorig.mjs --rigby <checkout> --psd <file.psd> --out <file.rigby>
//                           [--roles roles.json] [--sides sides.json]
//                           [--meshes deforming|all|none] [--ik true|false]
//                           [--workspace <dir>]   (the MCP --root; optional)
//
// roles.json / sides.json:
//   { "handwear-r": "arm", ... }      role overrides, per layer
//   { "handwear-r": "r", ... }       side overrides, per layer
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};

const rigby = path.resolve(opt('rigby', process.env.RIGBY2D_HOME
  || path.join(process.cwd(), '..', '..', '..', 'tools', 'rigby2d')));
const psd = path.resolve(opt('psd'));
const out = path.resolve(opt('out'));
const cli = path.join(rigby, 'bin', 'rigby.js');

if (!fs.existsSync(psd)) { console.error(`no such PSD: ${psd}`); process.exit(2); }

const readJson = (p) => (p ? JSON.parse(fs.readFileSync(p, 'utf8')) : null);
// A roles file may hold the roles directly, or nest them under "roles";
// the same for sides.
const pick = (obj, key) => {
  if (!obj) return null;
  if (obj[key] && typeof obj[key] === 'object') return obj[key];
  return obj;
};
const rolesFile = readJson(opt('roles'));
const sidesFile = readJson(opt('sides'));
const roles = pick(rolesFile, 'roles');
const sides = pick(sidesFile, 'sides');

function rigbyCli(cmdArgs, label) {
  console.log(`$ rigby ${cmdArgs.join(' ')}`);
  const outText = execFileSync('node', [cli, ...cmdArgs], { encoding: 'utf8' });
  try { console.log(JSON.stringify(JSON.parse(outText), null, 2).slice(0, 1200)); }
  catch { console.log(outText.slice(0, 800)); }
  return outText;
}

// ---- 1. import ----------------------------------------------------------
const imported = out.replace(/\.rigby$/, '.imported.rigby');
rigbyCli(['import-psd', psd, '--out', imported, '--force', '--json'], 'import');

// ---- 2. autorig ---------------------------------------------------------
const autorigArgs = ['call', 'autorig', '--path', imported, '--meshes', opt('meshes', 'all'),
  '--ik', opt('ik', 'true'), '--output', out, '--overwrite', 'true', '--json'];
if (roles) autorigArgs.push('--roles', JSON.stringify(roles));
if (sides) autorigArgs.push('--sides', JSON.stringify(sides));
rigbyCli(autorigArgs, 'autorig');

// ---- 3. report what AutoRig decided -------------------------------------
const detect = rigbyCli(['call', 'detect_parts', '--path', imported, '--json'], 'detect');
try {
  const d = JSON.parse(detect);
  console.log('\nlayer                 role        side   how');
  for (const p of d.parts ?? []) {
    console.log(`  ${p.name.padEnd(18)} ${String(p.role).padEnd(11)} ${String(p.side ?? '-').padEnd(6)} ${p.found}`);
  }
} catch { /* the JSON was already printed */ }

console.log(`\nNext: node rig_build.mjs --rigby ${rigby} --project ${out} --spec <spec.json>`);
