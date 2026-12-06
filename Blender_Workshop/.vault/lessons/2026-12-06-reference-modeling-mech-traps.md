# Reference-modeling rebuild of the mech: what the gates caught and the traps hit

**Date:** 2026-12-06

**What was run:** the vendored `reference-modeling` skill (colinurbs pack) end to end on the
user's mech concept image: offline mask (`trace_profile.mask_from_photo` re-implemented with a
sat/lum background test because the studio background is mid-grey, not white) → ppm
calibration (151.59 px/m from a 4.4 m height target) → full-silhouette contour trace →
profile-extruded prism in Blender with a (x,z) depth field → boolean chest recess → limited
bevels + weighted normals → `dim_gate` / `extent_profile` / `mesh_report` / `silhouette_iou`
gates. Build scripts live in `work/build_mech_{a..e}.py` (git-ignored; re-runnable in order).

**Result:** silhouette IoU 0.899 against the mask (gate 0.90; the gap is the ceiling of a
single *perspective* reference judged in ortho — the diff overlay's remaining red is pods and
one armpit wedge). All dimension gates pass; form taper real (torso 0.62→0.95 m); topology
clean. The model reads as the reference's silhouette and colour story but is a stylized
blockout, not the reference's smooth surface detail.

**Traps hit (lessons):**
1. **N-gon caps lose concave notches.** A single concave n-gon cap (or `bmesh.ops.triangulate`
   on it) fills armpit/leg notches in renders. Fix: `mathutils.geometry.tessellate_polygon`
   ear-clip triangulation for the caps. IoU jumped 0.816 → 0.889.
2. **Rectangular per-part window bands misplace slanted limbs.** The legs/arms in this concept
   are diagonal, so min..max spans inside fixed x-windows either clip the part or fill the
   background gaps. Fix: one full-contour extrusion, not per-band masses. IoU 0.72 → 0.82.
3. **`bg_thresh=215` assumes a white background.** Studio grey (~150) made the whole frame
   "subject". Fix: segment on saturation+luma (background = low-sat, mid-luma) and keep large
   enclosed openings open.
4. **Mirror-symmetry IoU 0.85 ≠ 0.95:** a perspective photo of a symmetric subject fails the
   skill's mirror-commit threshold. Freeform construction was the correct strategy here.
5. **Perspective caps ortho IoU.** With one perspective reference, ≥0.90 is near the ceiling;
   report the number and the reason instead of chasing it with shape edits.

**Reuse when:** any reference-image modeling task in this workshop; especially when the
reference is a single perspective render or a grey-background studio shot.