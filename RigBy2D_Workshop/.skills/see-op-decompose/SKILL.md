---
name: see-op-decompose
description: Use when turning one character illustration into a layered, rig-ready PSD with See-Through — runs the decomposition pipeline, then applies the post-processing a decomposition always needs: splitting bilateral layers into left and right halves (including shapes that touch, where connected components alone fails), repairing small features the model renders too faint (eyebrows, lashes), exporting every layer as a PNG with an order manifest, and running the quality audit for alpha halos and lost detail. Skip for the environment setup, for the rigging stage, or for artwork that is already layered.
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# see-op-decompose — illustration to rig-ready layered PSD

See-Through produces a good decomposition and then stops. The layers it
returns are **not** yet rig-ready, for three reasons that this skill fixes:

1. bilateral layers (both arms, both legs, both boots) are a single layer, so
   the two sides cannot move independently;
2. small features are rendered faint, so an eyebrow is a pale smudge;
3. nothing tells you what you actually got.

## Pipeline

```
input/character.png
   |
   |  1. decompose         See-Through -> 16-ish semantic layers
   v
psd/<name>.psd              the raw decomposition
   |
   |  2. split L/R         bilateral layers -> <layer>-l / <layer>-r
   |  3. repair faint      small features back to full strength
   v
psd/character_decomposed.psd     rig-ready, one slot per layer
   |
   |  4. export + audit    PNGs, manifest, quality report
   v
psd/layers_preview/
```

## 1. Decompose

```bash
node scripts/decompose.mjs --workspace <workspace> \
    --src <input.png> --out-dir <psd-dir> [--seed 42]
```

It runs `inference/scripts/inference_psd.py` from the repo root with the
local checkpoints, and leaves the raw PSD and its depth PSD in the output
directory.

The decomposition always produces the same *set* of semantic parts
(`front hair`, `back hair`, `headwear`, `face`, `eyebrow`, `eyelash`,
`irides`, `eyewhite`, `eyewear`, `ears`, `earwear`, `nose`, `mouth`, `neck`,
`neckwear`, `topwear`, `handwear`, `bottomwear`, `legwear`, `footwear`,
`tail`, `wings`, `objects`) — but several are empty for any given character.

## 2. Split bilateral layers

The convention throughout See-Through and Rigby2D: **the character's left is
on the image's right** when the character faces the viewer. So the image-left
half is named `-r`.

Two different splitters, because the shapes differ:

**Separate shapes** (two eyes, two irises) — connected components finds them
directly:

```bash
python scripts/split_components.py <psd> <layer> <out-dir>
```

**Touching shapes** (two boots overlapping at the toes) — connected
components sees one blob, so this cuts along the real boundary instead: the
transparent gap between the shapes gives the cut point on each row, and the
rows where the shapes are fused are interpolated from the rows above and
below, so the cut follows the natural waist rather than a straight line.

```bash
python scripts/split_fused_layer.py <psd> <layer> <out-dir>
```

It writes a `cut_check.png` showing the cut so it can be judged by eye.

### The built-in splitter, and when it breaks

See-Through ships `heuristic_partseg.py seg_wlr`, which splits by connected
components. It is the right tool when the shapes do not touch. It writes
`<stem>_lrsplit.psd`.

**It can crash on the way out.** After writing the PSD it writes a sidecar
JSON, and the upstream encoder does not handle `np.intc` — the type
OpenCV's `connectedComponentsWithStats` returns:

```
TypeError: Object of type intc is not JSON serializable
```

The PSD is already written at that point, so the split succeeded and only the
sidecar failed. `scripts/run_lr_split.py` wraps the same call with an
encoder that handles any numpy scalar.

## 3. Repair faint features

Small features come back with their alpha scaled down — a typical eyebrow
peaks at alpha 176 of 255, so it renders as a pale ghost.

`scripts/repair_faint_layer.mjs` keeps the model's **spatial** decision
(which pixels are the eyebrow) and restores the artwork's **strength**: the
alpha is rescaled to full range and the colour is taken from the original
illustration at the matching position.

```bash
node scripts/repair_faint_layer.mjs <psd> <source.png> <out.psd> [layerName]
```

The PSD canvas is the model's working size (1280×1280) and the source is
whatever it was; the mapping between them is fixed by the padding and
scaling the pipeline applies, and the script computes it rather than asking
you to.

**A layer is faint if its maximum alpha is well below 255 and it has no fully
opaque pixels.** Everything else has a normal anti-aliased edge band.

## 4. Rebuild the PSD with the splits

```bash
node scripts/rebuild_psd.mjs <in.psd> <source.png> <splits.json> <out.psd>
```

`splits.json` is a list of `{ "layer": "...", "dir": "<dir with split.json>" }`.
This replaces each named layer with its split halves and applies the faint
repair in the same pass.

## 5. Export and audit

```bash
python scripts/export_layers.py <psd> <out-dir>
python scripts/audit_layers.py <out-dir> <source.png> [<audit-dir>]
```

`export_layers.py` writes one PNG per layer plus `layers_manifest.json` with
the draw order, the canvas offsets, the coverage and the fringe strength per
layer.

`audit_layers.py` writes a contact sheet, a composite, a face zoom, and a
halo test — pixels inside a layer's opaque region whose colour is still close
to the original background. **Read the halo numbers with care**: they flag
legitimately light artwork (a white blouse, the white of an eye) as well as
real matte residue. The composite and the face zoom are the real judgement.

## Gotchas

- The scripts must run from the See-Through repo root; they resolve
  `common/` and `annotators/` relative to the working directory.
- Layer names with spaces are legal in Rigby2D but trip third-party Spine
  runtimes that split a region line on whitespace. Rename them before
  exporting if interoperability matters.
- The decomposition's layer **order** is its depth order, back to front. That
  order becomes the draw order downstream, so a layer that appears in front
  of the skirt but behind the hands will render wrong.
