---
name: 2drig-op-prepare-source
description: Use when a 2D rigging pipeline needs a source illustration — generating candidate anime/character images with the mmx CLI, ranking them against measurable quality gates instead of eyeballing them, alpha-keying a flat background to transparent PNG, and producing zoomed detail sheets for judging anatomy at pixel level. The alpha keying uses a connected-component flood rather than a colour threshold, so light clothing on a light background survives. Skip for: the user supplying the artwork already, texture maps and tiling (use mmx-draw), or image editing of existing assets.
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# 2drig-op-prepare-source — produce a riggable source illustration

Everything downstream (decomposition, rigging, animation) needs one thing: a
**single character on a flat background, fully inside the frame, with clean
edges**. This skill generates candidates, gates them numerically, and keys the
winner to transparency.

## The one rule that shapes everything

**The background colour must not appear in the character.** A white blouse on
a white background cannot be keyed by colour, and a grey one is only just
better. Choose a mid-tone background the character does not use, and prompt
for it explicitly.

## 1. Generate candidates

`scripts/pick_candidates.mjs` runs the mmx CLI over a set of prompts and
seeds, then scores every result against the gates below.

```bash
node scripts/pick_candidates.mjs --prompt "..." --seeds 7,11,23 \
    --width 1024 --height 1536 --out <dir>
```

It logs the prompts and seeds verbatim to `<dir>/prompts.md`, because a
measurement without the exact wording it came from is not reproducible.

### mmx levers that matter

| Lever | Effect |
| --- | --- |
| `plain solid uniform <colour> background, completely flat single colour background with no gradient no vignette no shadow` | removes baked light ramps and scenery |
| `whole figure visible from <top> to <bottom> with clear empty margin on all sides` | stops the crop |
| `relaxed A-pose with both arms angled slightly away from her sides` | keeps the limbs separable for rigging |
| `flat colour anime cel shading with clean crisp outlines and simple flat colour blocks` | flat colour blocks survive layer separation |
| `long straight hair with clearly separated front bangs and back hair` | gives the rig separate hair strands to bind |

**Three seeds minimum per phrasing.** The same prompt and seed reproduce the
same pixels exactly, so a single-seed comparison measures seed luck, not the
phrasing.

## 2. Gate the candidates

`scripts/qc_character.py` scores an image against nine gates and prints a
table. A candidate must pass all of them:

| Gate | Rule | Why |
| --- | --- | --- |
| `subject_present` | opaque fraction ≥ 0.06 | something was drawn |
| `subject_fraction` | opaque fraction ≤ 0.75 | not a full-frame wash |
| `vertical_span` | bbox height ≥ 0.80 of the image | whole body, head to feet |
| `horizontal_margin` | left+right empty ≥ 0.06 | limbs not cropped |
| `top_margin` / `bottom_margin` | empty ≥ 0.015 | head and feet not cropped |
| `border_clear` | no opaque pixel touches the border | nothing cut off |
| `flat_background` | the background is one uniform colour | keyable |
| `bg_corner_match` | the four corners agree | no scenery, no vignette |

```bash
python scripts/qc_character.py <dir> --sheet <dir>/contact_sheet.jpg
```

## 3. Look at it properly

Numbers do not judge style. `scripts/detail_sheet.py` cuts head / torso /
arms / legs zoomed panels so anatomy and rig-ability can actually be seen:

```bash
python scripts/detail_sheet.py <image> <out.jpg>
```

For a rigging source, the things to check by eye are: arms clear of the
torso, both legs separable, hair in distinct strands, and every clothing
piece distinct enough to become its own slot.

## 4. Key the background to transparency

```bash
python scripts/key_background.py <src.jpg> <dst.png>
```

It reports the background colour, the subject fraction, the bounding box and
how much of the background was reachable.

**Why connected components and not a colour threshold:** a colour threshold
punches holes in anything close to the background colour — a white blouse on
a 236-grey background is only 14 levels away and disappears. This keyer
floods from the image border through pixels close to the background colour
and keeps only the components that *touch the border*. The character is
enclosed by its own outline, so the interior light clothing is never reached
even though its colour is close.

It also de-finges: anti-aliased edge pixels are a mix of artwork and
background, so the background contribution is mixed back out.

### Check the key

```bash
python scripts/key_background.py <src> <dst.png>
# then composite dst.png over magenta and look at it
```

A good key has no magenta inside the silhouette and no halo around it.

## Gotchas

- The mmx CLI on Windows is a PowerShell shim; calling bare `mmx` from
  Python raises `FileNotFoundError`. Use the full path to `mmx.cmd`.
- `--width`/`--height` must be 512–2048 and a multiple of 8.
- The VLM (`mmx vision describe`) is useful for content QC — "is this a
  full-body anime girl, is the background plain" — but it is not a seam or
  rig-ability judge, and it can refuse harmless images.
