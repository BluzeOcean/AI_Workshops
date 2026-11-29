"""Build a zoomed detail sheet (head / arms+hands / legs+shoes) for a candidate,
so rigging-relevant anatomy can be judged at pixel level."""
import sys
from pathlib import Path

from PIL import Image

src = Path(sys.argv[1])
out = Path(sys.argv[2])
out.parent.mkdir(parents=True, exist_ok=True)
im = Image.open(src).convert("RGB")
W, H = im.size

regions = {
    "head":   (0.30, 0.00, 0.70, 0.22),
    "torso":  (0.25, 0.15, 0.75, 0.50),
    "arms":   (0.05, 0.18, 0.95, 0.50),
    "legs":   (0.20, 0.45, 0.80, 1.00),
}

crops = []
for name, (l, t, r, b) in regions.items():
    c = im.crop((int(l * W), int(t * H), int(r * W), int(b * H)))
    c = c.resize((720, int(720 * c.height / c.width)), Image.LANCZOS)
    crops.append((name, c))

pad, label_h = 10, 26
Htot = sum(c.height + label_h + pad for _, c in crops) + pad
sheet = Image.new("RGB", (740 + pad * 2, Htot), (22, 22, 26))
from PIL import ImageDraw
d = ImageDraw.Draw(sheet)
y = pad
for name, c in crops:
    d.text((pad + 4, y + 4), name, fill=(200, 200, 210))
    sheet.paste(c, (pad, y + label_h))
    y += c.height + label_h + pad
sheet.save(out, quality=94)
print("detail sheet ->", out, sheet.size)
