// Repair a faint layer in a decomposed PSD.
//
// See-Through separates small features spatially but renders them faint — a
// typical eyebrow peaks at alpha 176 of 255, so it reads as a pale ghost.
// This keeps the model's spatial decision (which pixels are the feature) and
// restores the artwork's strength: the alpha is rescaled to full range and
// the colour is taken from the original illustration.
//
// The PSD canvas is the model's working size (1280x1280) and the source is
// whatever it was; see-through centre-pads to a square then scales by
// 1280/1536, so
//     source_x = canvas_x * 1.2 - 256,   source_y = canvas_y * 1.2
//
// Usage:
//   node repair_faint_layer.mjs <psd> <source.png> <out.psd> [layerName]
//                             [--rigby <rigby2d checkout>]
import fs from 'node:fs';

import { decodePng } from '../../lib/png.mjs';
import { loadRigby } from '../../lib/rigby-core.mjs';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const positional = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));

const [psdPath, srcPath, outPath, layerName = 'eyebrow'] = positional;
if (!psdPath || !srcPath || !outPath) {
  console.error('usage: node repair_faint_layer.mjs <psd> <source.png> <out.psd> [layerName]');
  process.exit(2);
}

// ag-psd ships with Rigby2D; it is the PSD reader/writer to use.
const { readPsd, writePsd } = await loadRigby(opt('rigby'));

const bytes = new Uint8Array(fs.readFileSync(psdPath));
const psd = readPsd(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), {
  useImageData: true, skipCompositeImageData: true, skipThumbnail: true,
});
const src = decodePng(new Uint8Array(fs.readFileSync(srcPath)));

const all = (cs) => cs.flatMap((l) => [l, ...all(l.children ?? [])]);
const layer = all(psd.children).find((l) => l.name?.trim() === layerName);
if (!layer) throw new Error(`no layer named "${layerName}"`);
if (!layer.imageData) throw new Error(`layer "${layerName}" has no image data`);

const { width: w, height: h, data } = layer.imageData;
const left = layer.left ?? 0;
const top = layer.top ?? 0;

let amax = 0;
for (let i = 3; i < data.length; i += 4) if (data[i] > amax) amax = data[i];
if (!amax) throw new Error(`layer "${layerName}" is empty`);

const SCALE = 1.2;
const PAD_X = 256;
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
        r = src.data[s];
        g = src.data[s + 1];
        b = src.data[s + 2];
        if (a !== na) strengthened++;
      }
    }
    out[d] = r; out[d + 1] = g; out[d + 2] = b; out[d + 3] = na;
  }
}
layer.imageData = { width: w, height: h, data: out };

fs.writeFileSync(outPath, Buffer.from(writePsd(psd, { generateThumbnail: false })));
console.log(JSON.stringify({
  layer: layerName,
  canvasRect: [left, top, w, h],
  alphaBefore: { max: amax },
  alphaAfter: { max: 255 },
  pixelsStrengthened: strengthened,
  output: outPath,
}, null, 2));
