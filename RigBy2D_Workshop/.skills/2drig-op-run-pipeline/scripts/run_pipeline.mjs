// Run the whole pipeline, or any slice of it.
//
// The stages are described in a pipeline.json so the sequence is data, not
// code. Each stage is a command; this runner executes them in order, stops at
// the first failure, and prints what each one produced.
//
// Usage:
//   node run_pipeline.mjs --config pipeline.json [--from <stage>] [--to <stage>]
//                         [--stage <stage>] [--dry-run] [--set name=value ...]
//
// --set overrides a var, so the same recipe can be pointed at a scratch
// directory without editing the config.
//
// pipeline.json:
//   {
//     "vars": { "workspace": "...", "rigby": "...", ... },
//     "stages": [
//       { "name": "decompose",
//         "cmd": ["node", "{skills}/see-op-decompose/scripts/decompose.mjs",
//                  "--workspace", "{workspace}", "--src", "{workspace}/input/character.png",
//                  "--out-dir", "{workspace}/psd/see_through_out"] }
//     ]
//   }
// Placeholders of the form {name} are replaced with the vars, and
// {skills} is the directory holding this skill set.
//
// Two vars are special:
//   {skills}  - this skill set's directory
//   {py}      - the Python that has numpy / Pillow / scipy / psd-tools,
//                which is the See-Through environment's interpreter when it
//                exists, and plain "python" otherwise.

import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SKILLS = path.resolve(HERE, '..', '..');   // the .skills directory

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const flag = (name) => args.includes('--' + name);

const configPath = path.resolve(opt('config', path.join(HERE, '..', 'references', 'pipeline.json')));
const config = JSON.parse(fs.readFileSync(configPath, 'utf8'));

const HOME = process.env.HOME ?? process.env.USERPROFILE ?? '';
const vars = { ...(config.vars ?? {}) };
for (const [k, v] of Object.entries(vars)) {
  if (typeof v === 'string' && v.startsWith('~')) vars[k] = path.join(HOME, v.slice(1));
}
vars.skills = SKILLS;
if (vars.workspace) vars.workspace = path.resolve(vars.workspace.replace('{home}', HOME));

// --set name=value overrides a var.
for (let i = 0; i < args.length; i++) {
  if (args[i] !== '--set') continue;
  const pair = args[i + 1] ?? '';
  const eq = pair.indexOf('=');
  if (eq > 0) vars[pair.slice(0, eq)] = pair.slice(eq + 1);
}

// Vars may refer to other vars ("{workspace}/tools/rigby2d"), so expand
// until the values stop changing.
for (let pass = 0; pass < 8; pass++) {
  let changed = false;
  for (const [k, v] of Object.entries(vars)) {
    if (typeof v !== 'string') continue;
    const next = v.replace(/\{(\w+)\}/g, (m, name) => (vars[name] !== undefined && name !== k ? vars[name] : m));
    if (next !== v) { vars[k] = next; changed = true; }
  }
  if (!changed) break;
}

// The See-Through environment's interpreter, which is the one with numpy,
// Pillow, scipy and psd-tools on it.
function resolvePython() {
  const st = vars.seeThrough
    ?? process.env.SEE_THROUGH_HOME
    ?? path.join(vars.workspace ?? process.cwd(), 'tools', 'see-through');
  const candidates = [
    path.join(st, '.venv', 'Scripts', 'python.exe'),
    path.join(st, '.venv', 'bin', 'python'),
  ];
  for (const c of candidates) if (fs.existsSync(c)) return c;
  return 'python';
}

const resolveVar = (name) => (name === 'py' ? resolvePython() : vars[name]);

const fill = (s) => String(s).replace(/\{(\w+)\}/g, (m, k) => {
  const v = resolveVar(k);
  return v !== undefined ? v : m;
});

const stages = config.stages ?? [];
const names = stages.map((s) => s.name);
const only = opt('stage');
const from = opt('from');
const to = opt('to');

let start = 0;
let end = stages.length - 1;
if (from) { const i = names.indexOf(from); if (i < 0) { console.error(`no stage "${from}"`); process.exit(2); } start = i; }
if (to) { const i = names.indexOf(to); if (i < 0) { console.error(`no stage "${to}"`); process.exit(2); } end = i; }

const selected = stages.slice(start, end + 1).filter((s) => !only || s.name === only);

console.log(`pipeline: ${configPath}`);
console.log(`stages: ${selected.map((s) => s.name).join(' -> ')}\n`);

for (const stage of selected) {
  const cmd = stage.cmd.map(fill);
  console.log(`=== ${stage.name} ===`);
  if (stage.note) console.log(`    ${stage.note}`);
  console.log(`$ ${cmd.join(' ')}`);
  if (flag('dry-run')) { console.log('    (dry run)\n'); continue; }

  const cwd = stage.cwd ? fill(stage.cwd) : undefined;
  const started = Date.now();
  try {
    const out = execFileSync(cmd[0], cmd.slice(1), {
      cwd, stdio: 'inherit', encoding: 'utf8',
      env: { ...process.env, ...(stage.env ? Object.fromEntries(Object.entries(stage.env).map(([k, v]) => [k, fill(v)])) : {}) },
    });
    const secs = ((Date.now() - started) / 1000).toFixed(1);
    console.log(`    done in ${secs}s`);
    if (stage.produces) {
      for (const p of stage.produces) {
        const full = path.resolve(cwd ?? process.cwd(), fill(p));
        console.log(`    ${fs.existsSync(full) ? 'ok  ' : 'MISS'} ${full}`);
      }
    }
    console.log('');
  } catch (e) {
    console.error(`\nSTAGE FAILED: ${stage.name}`);
    if (e.stdout) console.error(String(e.stdout).slice(-3000));
    if (e.stderr) console.error(String(e.stderr).slice(-3000));
    process.exit(e.status ?? 1);
  }
}

console.log('pipeline complete');
