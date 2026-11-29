"""QC for character source illustrations.

Adapted from the mmx-draw skill's measure-then-judge loop, but for a full-body
character instead of a tileable texture. Gates here are about the artwork being
usable as a rigging source, not about tiling.

Gates (all must pass for a candidate to be approvable):
  subject_present    subject pixel fraction >= 0.06          (something is drawn)
  subject_fraction   subject pixel fraction <= 0.75          (not a full-frame wash)
  vertical_span      bbox height / image height >= 0.80      (whole body, head to feet)
  horizontal_margin  left+right empty margin >= 6% of width (limbs not cropped)
  top_margin         empty margin above head >= 1.5% of height
  bottom_margin      empty margin below feet >= 1.5% of height
  border_clear       no subject pixel touches the image border (no cropped limbs)
  flat_background    background is a single flat colour, uniform across the corners
  bg_corner_match   the 4 corners share one colour (no scenery/vignette)

Reported but NOT gated (informational):
  palette_size, flat_ratio (cel-shading proxy), subject_centroid_x
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def load(path):
    return Image.open(path).convert("RGB")


def subject_mask(img, tol=18):
    """Background key: pixels close to the corner colour become background."""
    a = np.asarray(img).astype(np.int16)
    corners = np.concatenate([
        a[:6, :6].reshape(-1, 3), a[:6, -6:].reshape(-1, 3),
        a[-6:, :6].reshape(-1, 3), a[-6:, -6:].reshape(-1, 3),
    ])
    bg = np.median(corners, axis=0)
    dist = np.abs(a - bg).max(axis=2)
    return dist > tol, bg


def analyse(path):
    img = load(path)
    W, H = img.size
    a = np.asarray(img).astype(np.int16)
    mask, bg = subject_mask(img)

    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return {"file": Path(path).name, "error": "empty subject"}

    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    frac = float(mask.mean())

    border = 6
    touches = (
        mask[:border, :].any() or mask[-border:, :].any()
        or mask[:, :border].any() or mask[:, -border:].any()
    )

    corners = np.array([
        a[:6, :6].reshape(-1, 3).mean(axis=0),
        a[:6, -6:].reshape(-1, 3).mean(axis=0),
        a[-6:, :6].reshape(-1, 3).mean(axis=0),
        a[-6:, -6:].reshape(-1, 3).mean(axis=0),
    ])
    corner_spread = float(corners.max(axis=0).mean() - corners.min(axis=0).mean())

    flat_bg = bool(np.abs(a - bg).max(axis=2)[~mask].max() <= 40)

    # cel-shading proxy: how much of the subject is made of large uniform colour regions
    q = (a // 32).astype(np.int32)
    codes = q[:, :, 0] * 64 + q[:, :, 1] * 8 + q[:, :, 2]
    sub = codes[mask]
    uniq, counts = np.unique(sub, return_counts=True)
    flat_ratio = float(counts.max() / max(1, sub.size))

    colours = img.getcolors(maxcolors=1 << 22) or []
    palette_size = len(colours)

    return {
        "file": Path(path).name,
        "path": str(Path(path).resolve()),
        "size": [W, H],
        "bg_rgb": [int(v) for v in bg],
        "subject_fraction": round(frac, 4),
        "bbox": [x0, y0, x1, y1],
        "vertical_span": round((y1 - y0 + 1) / H, 4),
        "horizontal_margin": round((x0 + (W - 1 - x1)) / W, 4),
        "top_margin": round(y0 / H, 4),
        "bottom_margin": round((H - 1 - y1) / H, 4),
        "border_clear": not touches,
        "flat_background": flat_bg,
        "bg_corner_match": corner_spread <= 12.0,
        "corner_spread": round(corner_spread, 2),
        "palette_size": palette_size,
        "flat_ratio": round(flat_ratio, 4),
        "centroid_x": round(float(xs.mean()) / W, 4),
    }


GATES = {
    "subject_present": lambda m: m["subject_fraction"] >= 0.06,
    "subject_fraction": lambda m: m["subject_fraction"] <= 0.75,
    "vertical_span": lambda m: m["vertical_span"] >= 0.80,
    "horizontal_margin": lambda m: m["horizontal_margin"] >= 0.06,
    "top_margin": lambda m: m["top_margin"] >= 0.015,
    "bottom_margin": lambda m: m["bottom_margin"] >= 0.015,
    "border_clear": lambda m: m["border_clear"],
    "flat_background": lambda m: m["flat_background"],
    "bg_corner_match": lambda m: m["bg_corner_match"],
}


def main(argv):
    files = sorted(Path(argv[1]).glob("*.jpg")) if len(argv) > 1 else []
    files += sorted(Path(argv[1]).glob("*.png")) if len(argv) > 1 else []
    rows = []
    for f in files:
        m = analyse(f)
        if "error" in m:
            rows.append(m)
            continue
        m["gates"] = {k: bool(fn(m)) for k, fn in GATES.items()}
        m["passed"] = all(m["gates"].values())
        rows.append(m)

    print(json.dumps(rows, indent=2))

    if "--sheet" in argv:
        sheet = Path(argv[argv.index("--sheet") + 1])
        build_sheet([r for r in rows if "error" not in r], sheet)
        print("contact sheet ->", sheet)


def build_sheet(rows, out, cols=3, cell=(512, 768)):
    out.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    n = len(rows)
    r = (n + cols - 1) // cols
    pad = 8
    sheet = Image.new("RGB", (cols * cell[0] + pad * (cols + 1),
                              r * cell[1] + pad * (r + 1)), (24, 24, 28))
    for i, row in enumerate(rows):
        p = Path(row["path"])
        if not p.exists():
            p = p.with_suffix(".png")
        im = Image.open(p).convert("RGB")
        im.thumbnail((cell[0], cell[1]))
        cx = pad + (i % cols) * (cell[0] + pad) + (cell[0] - im.width) // 2
        cy = pad + (i // cols) * (cell[1] + pad) + (cell[1] - im.height) // 2
        sheet.paste(im, (cx, cy))
    sheet.save(out, quality=92)


if __name__ == "__main__":
    main(sys.argv)
