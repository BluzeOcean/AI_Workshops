"""Split a PSD layer into character-left / character-right halves by shape.

The eyes and irises each hold two separate shapes in one layer. AutoRig needs
one layer per side so it can build a separate bone for each eye (the blink
animates them independently). Connected components finds the two shapes
directly, because unlike the boots they do not touch.

Naming follows the same convention as See-Through and Rigby2D: the character's
right is on the image's left when the character faces the viewer, so the
image-left shape is named '-r'.

Writes two cropped RGBA PNGs plus split.json for the PSD rebuild step.
"""
import json
import sys
from pathlib import Path

import cv2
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
mask = (rgba[..., 3] > 10).astype(np.uint8)
H, W = mask.shape

n, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
if n < 3:
    raise SystemExit(f"'{layer_name}' has {n - 1} shape(s); cannot split")

# Two biggest components, ordered left to right by centroid x.
order = sorted(range(1, n), key=lambda i: -stats[i, -1])[:2]
order.sort(key=lambda i: centroids[i][0])
print(f"'{layer_name}': {n - 1} components, two largest areas "
      f"{stats[order[0], -1]} and {stats[order[1], -1]}, "
      f"centroid x {centroids[order[0]][0]:.1f} and {centroids[order[1]][0]:.1f}")

out = []
for comp, suffix in zip(order, ("r", "l")):
    sel = labels == comp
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

(out_dir / "split.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print("split ->", out_dir / "split.json")
