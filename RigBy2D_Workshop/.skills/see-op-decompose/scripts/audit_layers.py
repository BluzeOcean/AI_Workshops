"""Audit the decomposed layers visually and numerically.

Builds:
  1. a contact sheet of every layer on a checkerboard
  2. a reconstructed composite of all layers in draw order (background order)
  3. a zoomed face-region comparison: the composite vs the original source
  4. a halo test: pixels inside a layer's opaque region whose colour is close
     to the original background grey (a matte left over from the keying)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PREV = Path(sys.argv[1])
SRC = Path(sys.argv[2]) if len(sys.argv) > 2 else None
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else PREV.parent
BG_GREY = np.array([236, 235, 233])
OUT.mkdir(parents=True, exist_ok=True)

man = json.loads((PREV / "layers_manifest.json").read_text(encoding="utf-8"))
layers = [l for l in man["layers"] if "error" not in l]


def checker(size, sq=16):
    w, h = size
    y, x = np.mgrid[0:h, 0:w]
    c = ((x // sq + y // sq) % 2).astype(np.uint8)
    img = np.where(c[..., None] == 0, 60, 95).astype(np.uint8)
    return np.repeat(img, 3, axis=2)


# ---- 1. contact sheet -------------------------------------------------
TH = 260
tiles = []
for l in layers:
    im = Image.open(PREV / l["file"]).convert("RGBA")
    im.thumbnail((TH, TH))
    canvas = Image.new("RGBA", (TH, TH + 20), (26, 26, 30, 255))
    canvas.paste(im, ((TH - im.width) // 2, (TH - im.height) // 2), im)
    tiles.append((l["name"], canvas))

cols = 4
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * TH, rows * (TH + 20)), (26, 26, 30))
for i, (_, t) in enumerate(tiles):
    sheet.paste(t.convert("RGB"), ((i % cols) * TH, (i // cols) * (TH + 20)))
sheet.save(OUT / "layers_contact_sheet.png")
print("contact sheet ->", OUT / "layers_contact_sheet.png")

# ---- 2/3. composite in draw order ------------------------------------
canvas = Image.open(PREV / layers[0]["file"]).convert("RGBA")
W = max(Image.open(PREV / l["file"]).width for l in layers)
H = max(Image.open(PREV / l["file"]).height for l in layers)
comp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for l in layers:
    im = Image.open(PREV / l["file"]).convert("RGBA")
    comp.alpha_composite(im)
comp.save(OUT / "layers_composite.png")
print("composite ->", OUT / "layers_composite.png")

# ---- 4. halo test -----------------------------------------------------
print(f"\n{'layer':<14}{'halo px':<10}{'halo %':<9}{'bg-ish edge':<12}verdict")
for l in layers:
    a = np.asarray(Image.open(PREV / l["file"]).convert("RGBA")).astype(np.int16)
    alpha = a[..., 3]
    solid = alpha > 200
    if not solid.any():
        print(f"{l['name']:<14}{'-':<10}{'-':<9}{'-':<12}EMPTY")
        continue
    d = np.abs(a[..., :3] - BG_GREY).max(axis=2)
    bgish = solid & (d <= 10)
    n = int(bgish.sum())
    pct = 100.0 * n / max(1, int(solid.sum()))
    # the outermost 2px band of the opaque area
    band = solid & ~(np.roll(solid, 3, 0) & np.roll(solid, -3, 0)
                     & np.roll(solid, 3, 1) & np.roll(solid, -3, 1))
    edge_bg = int((bgish & band).sum())
    verdict = "CLEAN" if pct < 1.0 else ("light halo" if pct < 5 else "HALO")
    print(f"{l['name']:<14}{n:<10}{pct:<9.2f}{edge_bg:<12}{verdict}")

# ---- 5. face zoom -----------------------------------------------------
if SRC and SRC.exists():
    src = Image.open(SRC).convert("RGBA")
    # The source is 1024x1536; the PSD canvas is 1280x1280. Find the head by
    # scanning for the topmost opaque row in the composite.
    ca = np.asarray(comp)[..., 3]
    ys = np.nonzero(ca.any(axis=1))[0]
    if len(ys):
        top = int(ys.min())
        print(f"\ncomposite opaque rows: {ys.min()}..{ys.max()} of {H}")
        scale = src.width / comp.width if comp.width else 1
        # head region = top 22% of the composite height
        hband = int(H * 0.22)
        face = comp.crop((0, top, comp.width, min(H, top + hband)))
        face = face.resize((face.width * 2, face.height * 2), Image.LANCZOS)
        face.save(OUT / "face_zoom.png")
        print("face zoom ->", OUT / "face_zoom.png")
