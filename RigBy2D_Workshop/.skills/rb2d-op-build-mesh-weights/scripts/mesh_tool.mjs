// Generate dense triangulated meshes with smooth distance-based weights on
// Rigby2D slots.
//
// This drives Rigby2D's OWN mesh engine rather than reimplementing it:
//   core/meshgen.js  -> generateMesh(alpha, options)  (alpha outline -> mesh)
//   core/meshgeom.js -> autoWeights(points, bones)     (distance-based skinning)
//   core/pose.js     -> Pose                           (setup-pose world transforms)
// so the result is ordinary, editable Rigby2D rig data.
//
// Vertex placement follows the editor's own convention (core/pose.js quads()):
//   image pixel (px,py) -> uv (px/W, py/H) -> attachment-local (px - W/2, H/2 - py)
//   -> apply(boneWorld * attachmentOffset)
// The image-pixel -> world map is recovered from the attachment's existing
// corners with the same least-squares affine fit the editor uses
// (editor/meshtool.js fitAffine), so an attachment is replaced in place and
// the artwork does not move.
//
// Usage:
//   node mesh_tool.mjs --rigby <checkout> --project <file.rigby>
//                       --spec <spec.json> [--out <file.rigby>]
//
// spec.json:
//   { "slots": [ { "slot": "back_hair", "slotBone": "back_hair_center_1",
//                  "bones": ["back_hair_center_1", ...],
//                  "points": 56, "interior": "high", "minAngle": 18,
//                  "holes": false, "threshold": 128, "expand": 2,
//                  "smoothing": 1 } ] }

import fs from 'node:fs';
import path from 'node:path';

import { loadRigby } from '../../lib/rigby-core.mjs';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};

const projectPath = path.resolve(opt('project'));
const specPath = path.resolve(opt('spec'));
const outPath = opt('out') ? path.resolve(opt('out')) : projectPath;

if (!fs.existsSync(projectPath)) { console.error(`no such project: ${projectPath}`); process.exit(2); }
if (!fs.existsSync(specPath)) { console.error(`no such spec: ${specPath}`); process.exit(2); }

const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const R = await loadRigby(opt('rigby'));
const { generateMesh, autoWeights, toAffine, loadProject, workfileBytes, decodePng } = R;

const p = await loadProject(projectPath);
const doc = p.doc;
const pose = new R.Pose(doc);

const pngs = new Map();
for (const [k, v] of p.entries) {
  if (k.startsWith('images/') && k.endsWith('.png')) pngs.set(k.slice(7, -4), v);
}

/** Least squares affine fit uv -> world (editor/meshtool.js fitAffine). */
function fitAffine(uvs, points) {
  const m = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  const rx = [0, 0, 0];
  const ry = [0, 0, 0];
  uvs.forEach(([u, v], i) => {
    const r = [u, v, 1];
    for (let a = 0; a < 3; a++) {
      for (let b = 0; b < 3; b++) m[a][b] += r[a] * r[b];
      rx[a] += r[a] * points[i][0];
      ry[a] += r[a] * points[i][1];
    }
  });
  const cx = solve3(m, rx);
  const cy = solve3(m, ry);
  return ([u, v]) => [cx[0] * u + cx[1] * v + cx[2], cy[0] * u + cy[1] * v + cy[2]];
}

function solve3(m, r) {
  const det = (a) => a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0]) + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]);
  const d = det(m) || 1e-12;
  return [0, 1, 2].map((k) => det(m.map((row, i) => row.map((v, j) => (j === k ? r[i] : v)))) / d);
}

/** The uv -> world mapping of the attachment as it stands now. */
function existingMapping(slotIndex, att) {
  const W = att.width;
  const H = att.height;
  if (att.type === 'mesh' && (att.weights || att.vertices)) {
    const flat = pose.worldVertices(doc, slotIndex, att);
    const points = [];
    for (let i = 0; i + 1 < flat.length; i += 2) points.push([flat[i], flat[i + 1]]);
    const uvs = [];
    for (let i = 0; i + 1 < att.uvs.length; i += 2) uvs.push([att.uvs[i], att.uvs[i + 1]]);
    if (uvs.length >= 3 && points.length === uvs.length) return { uvs, points };
  }
  // Region: the four corners, as core/pose.js quads() lays them out.
  const m = pose.attachmentWorld(doc, slotIndex, att);
  const hw = W * 0.5;
  const hh = H * 0.5;
  const uvs = [[0, 0], [1, 0], [1, 1], [0, 1]];
  const points = [[-hw, hh], [hw, hh], [hw, -hh], [-hw, -hh]].map((q) => m.apply(q));
  return { uvs, points };
}

const report = [];
const rebinds = [];

for (const s of spec.slots) {
  const si = doc.slotIndex(s.slot);
  if (si === null) throw new Error(`no slot named "${s.slot}"`);
  const slot = doc.slots[si];
  const att = doc.attachment(si, slot.attachment) ?? slot.attachments[0];
  if (!att) throw new Error(`slot "${s.slot}" has no attachment`);

  const imageName = att.image ?? att.name;
  const bytes = pngs.get(imageName);
  if (!bytes) throw new Error(`no image "${imageName}" for slot "${s.slot}"`);
  const rgba = decodePng(bytes);
  const alphaData = new Uint8Array(rgba.width * rgba.height);
  for (let i = 0; i < alphaData.length; i++) alphaData[i] = rgba.data[i * 4 + 3];
  const alpha = { width: rgba.width, height: rgba.height, data: alphaData };

  const { uvs: oldUvs, points: oldPoints } = existingMapping(si, att);
  const toWorld = fitAffine(oldUvs, oldPoints);

  const gen = generateMesh(alpha, {
    points: s.points ?? 32,
    threshold: s.threshold ?? 128,
    expand: s.expand ?? 2,
    smoothing: s.smoothing ?? 1,
    interior: s.interior ?? 'medium',
    islands: s.islands ?? 'largest',
    holes: s.holes ?? false,
    minAngle: s.minAngle ?? 0,
  });
  if (!gen) throw new Error(`mesh generation found nothing solid in slot "${s.slot}"`);

  const uvPairs = [];
  for (let i = 0; i + 1 < gen.uvs.length; i += 2) uvPairs.push([gen.uvs[i], gen.uvs[i + 1]]);
  const worldPoints = uvPairs.map(toWorld);

  // Bone segments for the distance-based weighting: each bone as a world-space
  // segment from its origin along its length (as editor/meshtool.js bindMesh does).
  const segments = [];
  for (const name of s.bones) {
    const bi = doc.boneIndex(name);
    if (bi === null) throw new Error(`no bone named "${name}" (slot "${s.slot}")`);
    const bone = doc.bones[bi];
    const len = bone.length ?? 0;
    segments.push({
      bone: bi,
      from: pose.world[bi].apply([0, 0]),
      to: pose.world[bi].apply([len, 0]),
    });
  }
  if (!segments.length) throw new Error(`slot "${s.slot}" has no bones to bind to`);

  const weights = autoWeights(worldPoints, segments);

  att.type = 'mesh';
  att.width = rgba.width;
  att.height = rgba.height;
  att.uvs = gen.uvs;
  att.hull = gen.hull;
  att.triangles = gen.triangles;
  if (gen.edges) att.edges = gen.edges; else delete att.edges;
  att.weights = worldPoints.map((pt, i) => weights[i].map(({ bone, weight }) => {
    const [x, y] = pose.world[bone].inverse().apply(pt);
    return { bone, x, y, weight };
  }));
  delete att.vertices;

  if (s.slotBone) {
    const bi = doc.boneIndex(s.slotBone);
    if (bi === null) throw new Error(`no bone named "${s.slotBone}" (slot "${s.slot}")`);
    rebinds.push({ slot: s.slot, from: doc.bones[slot.bone].name, to: s.slotBone, index: bi });
  }

  const influenceCounts = {};
  for (const v of att.weights) for (const w of v) influenceCounts[w.bone] = (influenceCounts[w.bone] ?? 0) + 1;

  report.push({
    slot: s.slot,
    image: imageName,
    imageSize: [rgba.width, rgba.height],
    vertices: worldPoints.length,
    hull: gen.hull,
    triangles: gen.triangles.length / 3,
    outlines: gen.outlines,
    bones: s.bones,
    influencesPerBone: Object.fromEntries(
      Object.entries(influenceCounts).map(([b, n]) => [doc.bones[b].name, n]),
    ),
    meanInfluences: (att.weights.reduce((s2, v) => s2 + v.length, 0) / att.weights.length).toFixed(2),
    blendedVertices: att.weights.filter((v) => v.length > 1).length,
  });
}

// Re-bind the slots last: a weighted mesh is placed by its weights, so
// moving the slot's bone does not move the artwork.
for (const r of rebinds) {
  const si = doc.slotIndex(r.slot);
  doc.slots[si].bone = r.index;
}

fs.writeFileSync(outPath, workfileBytes(doc, pngs));

console.log(JSON.stringify({
  project: projectPath,
  output: outPath,
  totals: {
    slots: report.length,
    vertices: report.reduce((s, r) => s + r.vertices, 0),
    triangles: report.reduce((s, r) => s + r.triangles, 0),
    blendedVertices: report.reduce((s, r) => s + r.blendedVertices, 0),
  },
  rebinds: rebinds.map((r) => `${r.slot}: ${r.from} -> ${r.to}`),
  slots: report,
}, null, 2));
