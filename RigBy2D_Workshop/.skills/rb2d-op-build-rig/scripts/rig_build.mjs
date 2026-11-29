// Build a target bone hierarchy in a Rigby2D project.
//
// The spec is one table that fully defines the rig: every bone, its final
// parent, and its final world transform. The builder renames the bones
// AutoRig produced, drops the ones that are not wanted, adds the ones that
// are missing, re-parents everything to its spec parent, and then places each
// bone at its world position.
//
// Because the world transform of every bone is given explicitly, and because
// re-parenting is followed by recomputing the setup, the artwork does not
// move: a bone that was at world (x, y) before the rebuild is at world
// (x, y) after it.
//
// Usage:
//   node rig_build.mjs --rigby <rigby2d checkout> --project <file.rigby>
//                      --spec <spec.json> [--out <file.rigby>]
//
// spec.json:
//   {
//     "renames": { "hip": "hip_pelvis", "upperarm_l": "upper_arm_L" },
//     "drop":    ["ik_hand_l", "ik_foot_l"],
//     "bones":   [ ["name", "parent", worldX, worldY, worldRotation, length], ... ]
//   }
// The "bones" table must be written parent-first.

import fs from 'node:fs';
import path from 'node:path';

import { loadRigby } from '../../lib/rigby-core.mjs';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};

const rigby = path.resolve(opt('rigby', process.env.RIGBY2D_HOME
  || path.join(process.cwd(), '..', '..', '..', 'tools', 'rigby2d')));
const projectPath = path.resolve(opt('project'));
const specPath = path.resolve(opt('spec'));
const outPath = opt('out') ? path.resolve(opt('out')) : projectPath;

if (!fs.existsSync(projectPath)) { console.error(`no such project: ${projectPath}`); process.exit(2); }
if (!fs.existsSync(specPath)) { console.error(`no such spec: ${specPath}`); process.exit(2); }

const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const R = await loadRigby(opt('rigby'));
const { toAffine, transform, makeBone, loadProject, workfileBytes } = R;
const p = await loadProject(projectPath);
const doc = p.doc;

const pngs = new Map();
for (const [k, v] of p.entries) {
  if (k.startsWith('images/') && k.endsWith('.png')) pngs.set(k.slice(7, -4), v);
}

// ---- 1. drop ------------------------------------------------------------
for (const name of spec.drop ?? []) {
  const i = doc.bones.findIndex((b) => b.name === name);
  if (i >= 0) { doc.removeBone(i); console.log(`dropped ${name}`); }
}

// ---- 2. rename ----------------------------------------------------------
for (const [from, to] of Object.entries(spec.renames ?? {})) {
  const b = doc.bones.find((x) => x.name === from);
  if (!b) { console.warn(`no bone named "${from}", rename skipped`); continue; }
  b.name = to;
}
if (spec.renames) console.log(`renamed ${Object.keys(spec.renames).length} bones`);

// ---- 3. add and re-parent ------------------------------------------------
// The spec's parent column is the final parent of every bone.
const known = new Set(doc.bones.map((b) => b.name));
for (const [name, parent] of spec.bones) {
  if (known.has(name)) continue;
  const pi = doc.bones.findIndex((b) => b.name === parent);
  if (pi < 0) throw new Error(`parent "${parent}" of "${name}" does not exist yet`);
  doc.addBone(makeBone(name, pi, transform(0, 0, 0), 0));
  known.add(name);
}
for (const [name, parent] of spec.bones) {
  const bi = doc.bones.findIndex((b) => b.name === name);
  const pi = doc.bones.findIndex((b) => b.name === parent);
  if (bi < 0 || pi < 0) continue;
  if (doc.bones[bi].parent !== pi) {
    doc.reparentBone(bi, pi);
    console.log(`reparented ${name} -> ${parent}`);
  }
}

// ---- 4. place every bone at its world transform --------------------------
// Parent-first, so a parent's final transform is known before its child.
function worldOf(index, cache = new Map()) {
  if (cache.has(index)) return cache.get(index);
  const b = doc.bones[index];
  const local = toAffine(b.setup);
  const w = b.parent === null || b.parent === undefined ? local : worldOf(b.parent, cache).mul(local);
  cache.set(index, w);
  return w;
}
const cache = new Map();
for (const [name, , wx, wy, wrot, len] of spec.bones) {
  const i = doc.bones.findIndex((b) => b.name === name);
  if (i < 0) continue;
  const b = doc.bones[i];
  const parentWorld = b.parent === null || b.parent === undefined
    ? toAffine({ x: 0, y: 0, rotation: 0, scale_x: 1, scale_y: 1, shear_x: 0, shear_y: 0 })
    : worldOf(b.parent, cache);
  const [lx, ly] = parentWorld.inverse().apply([wx, wy]);
  b.setup = {
    x: lx, y: ly, rotation: wrot - parentWorld.rotation(),
    scale_x: 1, scale_y: 1, shear_x: 0, shear_y: 0,
  };
  b.length = len;
  cache.delete(i);
}

// ---- 5. report and write -------------------------------------------------
const wc = new Map();
console.log('\nbones (world):');
for (let i = 0; i < doc.bones.length; i++) {
  const b = doc.bones[i];
  const w = worldOf(doc.bones.findIndex((x) => x.name === b.name), wc);
  let depth = 0, k = b.parent;
  while (k !== null && k !== undefined) { depth++; k = doc.bones[k].parent; }
  console.log(`  ${'  '.repeat(depth)}${b.name.padEnd(22)}`
    + `(${w.tx.toFixed(1)}, ${w.ty.toFixed(1)})  rot ${w.rotation().toFixed(1)}  len ${(b.length ?? 0).toFixed(1)}`);
}

fs.writeFileSync(outPath, workfileBytes(doc, pngs));
console.log(`\nwrote ${outPath}: ${doc.bones.length} bones, ${doc.slots.length} slots`);
