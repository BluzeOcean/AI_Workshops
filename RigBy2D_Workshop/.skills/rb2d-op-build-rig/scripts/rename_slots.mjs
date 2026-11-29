// Rename slots, attachments and images whose names contain spaces, so the
// exported skeleton and atlas use plain identifiers.
//
// A space in an atlas region name is legal in Rigby2D but trips several
// third-party Spine runtimes that split a region line on whitespace. The
// layer names in the PSD are untouched -- this only affects the Rigby2D
// project.
//
// Usage:
//   node rename_slots.mjs --rigby <checkout> --project <in.rigby> --out <out.rigby>
//                         ["from=to,from=to"]
import fs from 'node:fs';
import path from 'node:path';

import { loadRigby } from '../../lib/rigby-core.mjs';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const positional = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));

const projectPath = path.resolve(opt('project'));
const outPath = opt('out') ? path.resolve(opt('out')) : projectPath;
const pairs = (positional[0] ?? 'back hair=back_hair,front hair=front_hair')
  .split(',').map((s) => s.split('='));

const { loadProject, workfileBytes, renameSlotRefs } = await loadRigby(opt('rigby'));

const p = await loadProject(projectPath);
const doc = p.doc;

const pngs = new Map();
for (const [k, v] of p.entries) {
  if (k.startsWith('images/') && k.endsWith('.png')) pngs.set(k.slice(7, -4), v);
}

for (const [from, to] of pairs) {
  const si = doc.slotIndex(from);
  if (si === null) { console.log(`slot "${from}" not found, skipped`); continue; }

  renameSlotRefs(doc, from, to);
  doc.slots[si].name = to;

  for (const att of doc.slots[si].attachments) {
    if (att.name === from) att.name = to;
    // The slot points at its attachment by name.
    if (doc.slots[si].attachment === from) doc.slots[si].attachment = to;
    // The image (and so the atlas region) carries the old name.
    if (att.image === from) {
      att.image = to;
      if (pngs.has(from)) { pngs.set(to, pngs.get(from)); pngs.delete(from); }
      const im = doc.images.find((i) => i.name === from);
      if (im) im.name = to;
    }
  }
  console.log(`renamed slot "${from}" -> "${to}"`);
}

fs.writeFileSync(outPath, workfileBytes(doc, pngs));
console.log(`wrote ${outPath}: ${doc.bones.length} bones, ${doc.slots.length} slots, ${pngs.size} images`);
console.log('images:', [...pngs.keys()].join(', '));
