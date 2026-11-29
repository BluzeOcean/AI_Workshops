"""Export every PSD layer to a PNG preview and write a layer-order manifest.

Also audits each layer for the defects that matter downstream:
  - alpha halo: a bright/light fringe just inside the opaque edge (the classic
    sign of a matte left behind when the background was keyed out)
  - fringe strength: mean |edge colour - interior colour| on the outermost
    2px band of the opaque area
  - coverage: fraction of the layer's bounding box that is opaque
  - holes: fully transparent regions fully enclosed by opaque pixels
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from psd_tools import PSDImage

PSD = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

psd = PSDImage.open(PSD)
rows = []


def layer_rows(group, depth=0, order=None):
    """Walk the PSD tree, collecting layers back-to-front with their depth."""
    if order is None:
        order = []
    for layer in group:
        if layer.is_group():
            order = layer_rows(layer, depth + 1, order)
        else:
            order.append((depth, layer))
    return order


layers = layer_rows(psd)
print(f"PSD: {PSD.name}  canvas={psd.width}x{psd.height}  pixel layers={len(layers)}")

for i, (depth, layer) in enumerate(layers):
    name = layer.name.strip()
    safe = "".join(c if (c.isalnum() or c in "-_") else "_" for c in name)
    if not safe:
        safe = f"layer_{i:02d}"
    img = layer.topil()  # RGBA composite of the layer
    if img is None:
        rows.append({"index": i, "name": name, "depth": depth, "error": "no pixels"})
        continue

    a = np.asarray(img.convert("RGBA")).astype(np.int16)
    alpha = a[..., 3]
    solid = alpha > 200
    ys, xs = np.nonzero(solid)

    entry = {
        "index": i,
        "name": name,
        "depth": depth,
        "file": f"{safe}.png",
        "left": int(layer.left),
        "top": int(layer.top),
        "size": [img.width, img.height],
        "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
        "coverage": round(float(solid.mean()), 5),
        "visible": bool(layer.visible),
        "opacity": round(float(layer.opacity), 3),
    }

    if len(xs):
        # Fringe: mean colour distance between the outer 2px opaque band and
        # the interior of the shape.
        band = solid & ~(np.roll(solid, 3, 0) & np.roll(solid, -3, 0)
                         & np.roll(solid, 3, 1) & np.roll(solid, -3, 1))
        interior = solid & ~band
        if band.any() and interior.any():
            edge_rgb = a[band][:, :3].mean(axis=0)
            inner_rgb = a[interior][:, :3].mean(axis=0)
            entry["fringe_rgb"] = [round(float(v), 1) for v in edge_rgb]
            entry["interior_rgb"] = [round(float(v), 1) for v in inner_rgb]
            entry["fringe_strength"] = round(float(np.abs(edge_rgb - inner_rgb).mean()), 2)
        # holes: transparent pixels not reachable from the image border
        from scipy import ndimage
        free = ~solid
        lab, n = ndimage.label(free)
        if n:
            border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])))
            border.discard(0)
            enclosed = sum(int((lab == i).sum()) for i in range(1, n + 1) if i not in border)
            entry["enclosed_holes_px"] = enclosed
            entry["hole_ratio"] = round(enclosed / max(1, solid.sum()), 4)

    img.save(OUT / entry["file"])
    rows.append(entry)

manifest = {
    "psd": str(PSD),
    "canvas": [psd.width, psd.height],
    "layer_count": len(rows),
    "order_note": "index 0 is the backmost layer (drawn first); the last index is frontmost",
    "layers": rows,
}
(OUT / "layers_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

print(f"\n{'idx':<4}{'name':<16}{'px':<12}{'cover':<9}{'fringe':<9}{'holes':<9}file")
for r in rows:
    if "error" in r:
        print(f"{r['index']:<4}{r['name']:<16}{'-':<12}{'-':<9}{'-':<9}{'-':<9}{r['error']}")
        continue
    print(f"{r['index']:<4}{r['name']:<16}{str(r['bbox']):<12}{r['coverage']:<9.4f}"
          f"{r.get('fringe_strength', '-'):<9}{r.get('hole_ratio', '-'):<9}{r['file']}")
print(f"\nmanifest -> {OUT / 'layers_manifest.json'}")
