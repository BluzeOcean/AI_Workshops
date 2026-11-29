"""Alpha-key a flat-background character illustration for See-Through.

The background is one flat colour, but it can sit very close in value to the
character's own light clothing (grey 237 vs blouse white ~250), so a plain
colour-distance threshold would punch holes in the blouse. Instead:

  1. background colour = modal colour of the border ring
  2. seed mask = pixels within a tight tolerance of that colour
  3. keep only connected components of the seed mask that TOUCH the image
     border -- the character is enclosed by its own outline, so the interior
     white blouse stays out of the background component even though its
     colour is close to the background's
  4. alpha = 1 inside the character, 0 in the background, with a soft ramp
     over the tolerance band so anti-aliased edges do not alias
  5. de-fringe: pixels that are partly transparent carry a mix of the
     background colour into the artwork, so unmix it back out

Reports diagnostics so a bad key is visible rather than silent.
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

TIGHT = 6     # tolerance for "definitely background"
LOOSE = 26    # tolerance at which a pixel is fully opaque


def key(src, dst, report=None):
    img = Image.open(src).convert("RGB")
    a = np.asarray(img).astype(np.int16)
    H, W = a.shape[:2]

    # --- 1. background colour from the border ring -------------------------
    ring = np.concatenate([
        a[:4, :].reshape(-1, 3), a[-4:, :].reshape(-1, 3),
        a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3),
    ])
    counts = Counter(map(tuple, ring.tolist()))
    bg = np.array(counts.most_common(1)[0][0], dtype=np.int16)

    # --- 2. distance to background -----------------------------------------
    dist = np.abs(a - bg).max(axis=2)

    # --- 3. connected components of the tight mask, keep border-touching ---
    seed = dist <= TIGHT
    lab, n = ndimage.label(seed, structure=np.ones((3, 3), dtype=int))
    if n == 0:
        raise SystemExit("no background found")
    border_labels = set(np.unique(np.concatenate([
        lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]
    ])))
    border_labels.discard(0)
    bg_cc = np.isin(lab, list(border_labels))

    # largest background component should dominate the frame
    sizes = ndimage.sum(bg_cc, lab, range(1, n + 1))
    main = int(np.argmax(sizes)) + 1
    bg_main = lab == main
    leaked = bg_cc & ~bg_main
    leak_frac = float(leaked.sum()) / max(1, bg_cc.sum())

    # --- 4. alpha ----------------------------------------------------------
    # anything not reachable as background is solid artwork
    alpha = np.full((H, W), 255, dtype=np.uint8)
    alpha[bg_cc] = 0

    # soft ramp for pixels adjacent to the background: they are anti-aliased
    near = ndimage.binary_dilation(bg_cc, structure=np.ones((3, 3), dtype=bool)) & ~bg_cc
    ramp = np.clip((dist - TIGHT) / float(LOOSE - TIGHT), 0.0, 1.0)
    alpha[near] = np.round(ramp[near] * 255).astype(np.uint8)

    # --- 5. de-fringe ------------------------------------------------------
    out = a.astype(np.float32)
    af = alpha.astype(np.float32) / 255.0
    partial = (af > 0.02) & (af < 0.98)
    if partial.any():
        # observed = alpha*artwork + (1-alpha)*background  ->  artwork = (observed - (1-alpha)*bg)/alpha
        for c in range(3):
            ch = out[:, :, c]
            ch[partial] = (ch[partial] - (1.0 - af[partial]) * bg[c]) / af[partial]
        out = np.clip(out, 0, 255)

    rgba = np.dstack([out.astype(np.uint8), alpha])
    Image.fromarray(rgba, "RGBA").save(dst)

    if report:
        rep = {
            "src": str(src),
            "dst": str(dst),
            "size": [W, H],
            "bg_rgb": [int(v) for v in bg],
            "bg_fraction_of_frame": round(float(bg_cc.mean()), 4),
            "subject_fraction": round(float((alpha > 0).mean()), 4),
            "leaked_components": int(leaked.sum()),
            "leak_fraction_of_bg": round(leak_frac, 4),
            "opaque_subject_fraction": round(float((alpha == 255).mean()), 4),
            "soft_edge_fraction": round(float(((alpha > 0) & (alpha < 255)).mean()), 5),
            "bbox_of_subject": _bbox(alpha > 0, W, H),
        }
        print(rep)
    return rep if report else None


def _bbox(m, W, H):
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


if __name__ == "__main__":
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    dst.parent.mkdir(parents=True, exist_ok=True)
    key(src, dst, report=True)
