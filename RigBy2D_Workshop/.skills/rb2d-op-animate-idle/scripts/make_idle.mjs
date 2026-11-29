// Generate a seamless looping idle clip as a Rigby2D batch_edit operation
// list.
//
// The motion is data (a spec file); this script is the engine. Every curve
// is a sine or a raised cosine with the clip's period, so a phase delay
// shifts a curve without breaking the loop: f(t + duration) = f(t) for any
// phase. The pose at t = duration therefore equals the pose at t = 0.
//
// Two conventions this script handles, because both are easy to get wrong:
//
//   * a bone's translate channel is in its PARENT's frame, so a world-space
//     offset has to be rotated into that frame;
//   * a bone's scale channel is along its OWN axes, and a spine bone points
//     up, so its "vertical" scale is the x (length) axis.
//
// Usage:
//   node make_idle.mjs --rigby <checkout> --project <file.rigby>
//                      --spec <spec.json> --out <operations.json>
//
// The operations file is then applied with:
//   rigby call batch_edit --args-file <operations.json>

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
const outPath = path.resolve(opt('out', 'idle_ops.json'));

const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const DURATION = spec.duration ?? 3.0;
const STEP = spec.step ?? 0.25;
const NAME = spec.name ?? 'idle';

const KEYS = [];
for (let t = 0; t <= DURATION + 1e-9; t += STEP) KEYS.push(Math.round(t * 1000) / 1000);

const TAU = Math.PI * 2;
const breath = (t) => (1 - Math.cos((TAU * t) / DURATION)) / 2;
const lag = (t, d) => (1 - Math.cos((TAU * (t - d)) / DURATION)) / 2;
const sine = (t, d) => Math.sin((TAU * (t - d)) / DURATION);
const r = (n) => Math.round(n * 1e6) / 1e6;

const R = await loadRigby(opt('rigby'));
const { loadProject, toAffine } = R;
const p = await loadProject(projectPath);
const doc = p.doc;

function worldOf(index, cache = new Map()) {
  if (cache.has(index)) return cache.get(index);
  const b = doc.bones[index];
  const local = toAffine(b.setup);
  const w = b.parent === null || b.parent === undefined ? local : worldOf(b.parent, cache).mul(local);
  cache.set(index, w);
  return w;
}
const cache = new Map();
const boneIndex = new Map(doc.bones.map((b, i) => [b.name, i]));

/** A world-space offset expressed in a bone's parent frame. */
function toParentFrame(boneName, wx, wy) {
  const bi = boneIndex.get(boneName);
  if (bi === undefined) throw new Error(`no bone named "${boneName}"`);
  const b = doc.bones[bi];
  const parent = worldOf(b.parent, cache);
  const rot = parent.rotation() * Math.PI / 180;
  return [
    wx * Math.cos(-rot) - wy * Math.sin(-rot),
    wx * Math.sin(-rot) + wy * Math.cos(-rot),
  ];
}

const ops = [];
const key = (bone, channel, time, value, curve = 'linear') => {
  const op = { op: 'set_bone_key', animation: NAME, bone, channel, time, curve };
  if (channel === 'rotate') op.value = value;
  else op.y = value;
  ops.push(op);
};
/** A world-space translate key. */
const keyTranslate = (bone, time, wx, wy, curve = 'linear') => {
  const [lx, ly] = toParentFrame(bone, wx, wy);
  ops.push({ op: 'set_bone_key', animation: NAME, bone, channel: 'translate', time, x: r(lx), y: r(ly), curve });
};
/** A scale key along the bone's own length axis (x) and across it (y). */
const keyScale = (bone, time, sx, sy, curve = 'linear') => {
  ops.push({ op: 'set_bone_key', animation: NAME, bone, channel: 'scale', time, x: sx, y: sy, curve });
};

ops.push({ op: 'add_animation', name: NAME });

// ---- breathing core -------------------------------------------------------
// Each entry: a bone, how far it rises (world units) and how much it
// stretches along its own length (the "vertical" scale for an upright bone).
for (const b of spec.breath ?? []) {
  for (const t of KEYS) {
    const v = breath(t);
    if (b.translate) keyTranslate(b.bone, t, 0, r(b.translate * v));
    if (b.scale) keyScale(b.bone, t, r(1 + b.scale * v), 1);
  }
}

// ---- head and gaze --------------------------------------------------------
// The head lags the chest: a tilt, a bob that follows the breath late, and a
// small counter-rotation on the neck and head that offsets the chest rising.
const H = spec.head;
if (H) {
  for (const t of KEYS) {
    key(H.bone ?? 'head', 'rotate', t, r(H.tilt * sine(t, H.lag) - (H.counter ?? 0) * breath(t)));
    if (H.neck) key(H.neck, 'rotate', t, r(-(H.counter ?? 0) * breath(t)));
    if (H.bob) keyTranslate(H.bone ?? 'head', t, 0, r(H.bob * lag(t, H.lag)));
  }
}

// ---- overlapping secondary motion -----------------------------------------
// Each chain starts after a per-chain delay and each bone down the chain
// follows `chainStep` later, so the motion travels down the strand.
const CHAIN_STEP = spec.chainStep ?? 0.20;
for (const chain of spec.chains ?? []) {
  chain.amps.forEach((amp, i) => {
    const bone = `${chain.name}_${i + 1}`;
    const delay = (chain.base ?? 0) + i * CHAIN_STEP;
    for (const t of KEYS) key(bone, 'rotate', t, r(amp * sine(t, delay)));
  });
}

// ---- arm and shoulder relaxation ------------------------------------------
const A = spec.arms;
if (A) {
  for (const t of KEYS) {
    const s = sine(t, A.delay ?? 0);
    for (const side of ['L', 'R']) {
      const dir = side === 'L' ? 1 : -1;
      if (A.clavicle) key(`clavicle_${side}`, 'rotate', t, r(A.clavicle * dir * s));
      if (A.upperArm) key(`upper_arm_${side}`, 'rotate', t, r(A.upperArm * dir * s));
      if (A.forearm) key(`forearm_${side}`, 'rotate', t, r(A.forearm * dir * s));
    }
  }
}

// ---- the blink -------------------------------------------------------------
// Close, hold, open. The eye bones lie across the face, so their y axis is
// vertical.
const B = spec.blink;
if (B) {
  const times = [B.start, B.start + B.close, B.start + B.close + B.hold, B.start + B.close + B.hold + B.open];
  const values = [1, B.scale ?? 0.04, B.scale ?? 0.04, 1];
  const curves = ['easeInOut', 'linear', 'easeInOut'];
  for (const bone of B.bones) {
    for (let i = 0; i < times.length; i++) keyScale(bone, times[i], 1, values[i], curves[i]);
  }
}

fs.writeFileSync(outPath, JSON.stringify({ path: projectPath, operations: ops }, null, 1));

const byChannel = {};
for (const o of ops) if (o.op === 'set_bone_key') byChannel[o.channel] = (byChannel[o.channel] ?? 0) + 1;
const bones = new Set(ops.filter((o) => o.op === 'set_bone_key').map((o) => o.bone));
console.log(JSON.stringify({
  operations: ops.length,
  animatedBones: bones.size,
  keysByChannel: byChannel,
  keyTimes: KEYS.length,
  duration: DURATION, fps: spec.fps ?? 30, frames: Math.round(DURATION * (spec.fps ?? 30)),
  output: outPath,
}, null, 2));
