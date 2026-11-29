"""Split a PSD layer into character-left and character-right halves.

See-Through's own seg_wlr splits a part by connected components, which fails
when the two sides touch (here the two boots overlap at the toes, so the
footwear layer stayed whole) and a distance-transform watershed splits the
wrong thing (both maxima land in the same boot).

This cuts along the real boundary instead: for every row, the transparent gap
between the two shapes gives the cut point; across the rows where the shapes
are fused, the cut is interpolated between the rows above and below, so it
follows the natural waist rather than a straight line.

Convention (same as See-Through and Rigby2D): the character's right is on the
image's left when the character faces the viewer, so the image-left half is
named '-r'.

Writes two cropped RGBA PNGs plus a JSON describing where they sit on the PSD
canvas, for the Node step that rebuilds the PSD.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from psd_tools import PSDImage

psd_path = Path(sys.argv[1])
layer_name = sys.argv[2]
out_dir = Path(sys.argv[3])
out_dir.mkdir(parents=True, exist_ok=True)

psd = PSDImage.open(psd_path)
layer = next(l for l in psd if l.name.strip() == layer_name)
rgba = np.asarray(layer.topil().convert("RGBA"))
mask = rgba[..., 3] > 10
H, W = mask.shape


def runs_of(row):
    runs = []
    s = None
    for x in range(W):
        if row[x] and s is None:
            s = x
        elif not row[x] and s is not None:
            runs.append((s, x - 1))
            s = None
    if s is not None:
        runs.append((s, W - 1))
    return runs


# --- cut point per row --------------------------------------------------
anchor_left = None   # a column that is certainly inside the image-left shape
anchor_right = None  # ... and inside the image-right shape
for y in range(H):
    rs = runs_of(mask[y])
    if len(rs) >= 2:
        gap = (rs[0][1], rs[1][0])
        anchor_left = (gap[0] + gap[1]) / 2.0
        break

# find the widest row split to anchor the right shape
for y in range(H):
    rs = runs_of(mask[y])
    if len(rs) >= 2:
        anchor_right = rs[-1][0]

cut = np.zeros(H, dtype=np.float64)
known = []
for y in range(H):
    rs = runs_of(mask[y])
    if len(rs) >= 2:
        # the gap that separates the image-left shape from the image-right one
        idx = 0
        for i, r in enumerate(rs):
            if r[0] <= anchor_right:
                idx = i
        if idx + 1 < len(rs):
            cut[y] = (rs[idx][1] + rs[idx + 1][0]) / 2.0
            known.append(y)

if not known:
    raise SystemExit(f"no row of '{layer_name}' has a gap to cut along")

# interpolate the fused rows from the rows above and below
first, last = known[0], known[-1]
for y in range(H):
    if cut[y] == 0:
        if y <= first:
            cut[y] = cut[first]
        elif y >= last:
            cut[y] = cut[last]
        else:
            lo = max(k for k in known if k < y)
            hi = min(k for k in known if k > y)
            t = (y - lo) / (hi - lo)
            cut[y] = cut[lo] * (1 - t) + cut[hi] * t

cols = np.arange(W)[None, :]
left_mask = mask & (cols < cut[:, None])
right_mask = mask & (cols >= cut[:, None])

if not left_mask.any() or not right_mask.any():
    raise SystemExit(f"cut produced an empty side for '{layer_name}'")

out = []
for sel, suffix in ((left_mask, "r"), (right_mask, "l")):
    ys, xs = np.nonzero(sel)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    sub = rgba[y0:y1 + 1, x0:x1 + 1].copy()
    keep = sel[y0:y1 + 1, x0:x1 + 1]
    sub[..., 3] = np.where(keep, sub[..., 3], 0)
    name = f"{layer_name}-{suffix}"
    Image.fromarray(sub, "RGBA").save(out_dir / f"{name}.png")
    out.append({
        "name": name,
        "file": f"{name}.png",
        "left": layer.left + x0,
        "top": layer.top + y0,
        "width": x1 - x0 + 1,
        "height": y1 - y0 + 1,
        "pixels": int(sel.sum()),
    })
    print(f"{name}: canvas ({layer.left + x0},{layer.top + y0}) {x1-x0+1}x{y1-y0+1}  {int(sel.sum())} px")

# a visual check of the cut
vis = np.zeros((H, W, 3), np.uint8)
vis[..., 0] = rgba[..., 0] * 0.4
vis[..., 1] = rgba[..., 1] * 0.4
vis[..., 2] = rgba[..., 2] * 0.4
vis[left_mask] = (255, 60, 60)
vis[right_mask] = (60, 120, 255)
for y in range(H):
    vis[y, int(cut[y]), :] = (0, 255, 0)
Image.fromarray(vis).resize((W * 3, H * 3), Image.NEAREST).save(out_dir / "cut_check.png")
print("cut preview ->", out_dir / "cut_check.png")

(out_dir / "split.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print("split ->", out_dir / "split.json")
