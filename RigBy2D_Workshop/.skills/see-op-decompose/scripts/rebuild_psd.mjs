// Rebuild a decomposed PSD: apply the left/right layer splits and repair the
// faint layers, in one pass.
//
//   node rebuild_psd.mjs <in.psd> <source.png> <splits.json> <out.psd>
//                         [--rigby <rigby2d checkout>]
//
// splits.json: [{ "layer": "footwear", "dir": "<dir with split.json>" }, ...]
// Each split directory holds split.json describing the two halves (name,
// file, canvas offset and size) and the two PNGs.
import fs from 'node:fs';
import path from 'node:path';

import { decodePng } from '../../lib/png.mjs';
import { loadRigby } from '../../lib/rigby-core.mjs';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const positional = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));

const [inPsd, srcPng, splitsJson, outPsd] = positional;
if (!inPsd || !srcPng || !splitsJson || !outPsd) {
  console.error('usage: node rebuild_psd.mjs <in.psd> <source.png> <splits.json> <out.psd>');
  process.exit(2);
}

const { readPsd, writePsd } = await loadRigby(opt('rigby'));

const bytes = new Uint8Array(fs.readFileSync(inPsd));
const psd = readPsd(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), {
  useImageData: true, skipCompositeImageData: true, skipThumbnail: true,
});

const src = decodePng(new Uint8Array(fs.readFileSync(srcPng)));
const splits = JSON.parse(fs.readFileSync(splitsJson, 'utf8'));

// ---- 1. the layer splits --------------------------------------------------
for (const s of splits) {
  const children = psd.children ?? [];
  const idx = children.findIndex((l) => l.name?.trim() === s.layer);
  if (idx === -1) throw new Error(`no layer named "${s.layer}"`);

  const original = children[idx];
  const spec = JSON.parse(fs.readFileSync(path.join(s.dir, 'split.json'), 'utf8'));
  const newLayers = [];
  for (const part of spec) {
    const rgba = decodePng(new Uint8Array(fs.readFileSync(path.join(s.dir, part.file))));
    newLayers.push({
      ...original,
      name: part.name,
      left: part.left,
      top: part.top,
      width: rgba.width,
      height: rgba.height,
      imageData: { width: rgba.width, height: rgba.height, data: new Uint8ClampedArray(rgba.data) },
      children: undefined,
      canvas: undefined,
    });
  }
  children.splice(idx, 1, ...newLayers);
  console.log(`${s.layer} -> ${newLayers.map((l) => l.name).join(', ')} (at index ${idx})`);
}

// ---- 2. the faint layers --------------------------------------------------
const all = (cs) => cs.flatMap((l) => [l, ...all(l.children ?? [])]);
const SCALE = 1.2;
const PAD_X = 256;

for (const name of (opt('repair', 'eyebrow')).split(',')) {
  const layer = all(psd.children).find((l) => l.name?.trim() === name);
  if (!layer || !layer.imageData) {
    console.log(`layer "${name}" not found or has no pixels, skipped`);
    continue;
  }
  const { width: w, height: h, data } = layer.imageData;
  const left = layer.left ?? 0;
  const top = layer.top ?? 0;
  let amax = 0;
  for (let i = 3; i < data.length; i += 4) if (data[i] > amax) amax = data[i];
  if (!amax || amax >= 255) {
    console.log(`layer "${name}" is already at full strength (max alpha ${amax}), skipped`);
    continue;
  }
  const out = new Uint8ClampedArray(w * h * 4);
  let strengthened = 0;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const d = (y * w + x) * 4;
      const a = data[d + 3];
      const na = a > 0 ? Math.min(255, Math.round((a / amax) * 255)) : 0;
      let r = data[d], g = data[d + 1], b = data[d + 2];
      const sx = Math.round((left + x) * SCALE - PAD_X);
      const sy = Math.round((top + y) * SCALE);
      if (sx >= 0 && sy >= 0 && sx < src.width && sy < src.height) {
        const s = (sy * src.width + sx) * 4;
        if (src.data[s + 3] > 128) {
          r = src.data[s]; g = src.data[s + 1]; b = src.data[s + 2];
          if (a !== na) strengthened++;
        }
      }
      out[d] = r; out[d + 1] = g; out[d + 2] = b; out[d + 3] = na;
    }
  }
  layer.imageData = { width: w, height: h, data: out };
  console.log(`${name}: alpha max ${amax} -> 255, ${strengthened} px strengthened`);
}

fs.writeFileSync(outPsd, Buffer.from(writePsd(psd, { generateThumbnail: false })));
console.log(`wrote ${outPsd}`);
