# Critic delta list — prism-version mech (2026-12-06, fresh-eyes subagent)

Independent critic pass on the silhouette-extruded build (IoU 0.8986 vs 0.90 gate).
Magnitudes in px of the 768x1024 comparison frame, as % of body width W=657 px /
height H=666 px. Kept as the work queue for the next build direction (generate-then-
refine or procedural detail pass).

**Worst fault:** fused viewer-right torso flank — the reference leaves an open ~87 px
(13% W) armpit gap between torso and right arm over ~36% H; the extruded slab closes it
(10,869 px² = 40% of all model-only excess) and bulges ~9% W outboard. Removing just
this region lifts IoU to ≈0.933. The model's left armpit gap stays open, so the build
reads bilaterally asymmetric.

**Silhouette / placement:**
- Right waist cinch missing: reference tapers ~7% W inboard over y455-560; model edge is
  a straight terraced slab.
- Arm column runs ~9-11% H too long below the knuckle line (solid blocks to y729-730).
- Stance pinched: inner thigh edges ~3-5.5% W inboard, partly closing inner-leg gaps.
- Weapon pods: slabs sit ~7.6% W outboard and ~9% H lower than the reference clusters and
  carry zero barrel bores (reference shows 4x staggered 2x2 barrel clusters = 16 openings).
- Feet ~0.7% H short at the contact patch; right wrist outer edge inset 1.7% W.
- NOT a fault: global frame/scale — bbox matches reference within 0.5% W everywhere.

**3D form / detail (the substance of the complaint):**
- Pauldrons: uniform 90° terrace shelves instead of 4 overlapping convex rounded lames
  with rivet rows and open daylight slots.
- Torso: flat vertical planes with 3-4 shelf steps; reference has convex pectorals,
  sternum ridge, recessed abdominal taper, compound-curved flanks, side intake slats,
  amber clavicle lights. Boolean chest recess reads as a flat pocket.
- Head: flat door-slab with two square emissive eyes; missing crest, brow/visor band,
  jaw fangs, cheek vents, neck.
- Fists: featureless cubes; no finger grooves or thumb. Knees: plain boxes, no vents.
- Shoulder ball joints absent (reference shows dark spheres in each open armpit).

**Critic's conclusion:** single-profile-extrusion diagnosis confirmed — terraced depth
shelves instead of compound curves; over-fills rather than under-fills (model-only excess
27,387 px² vs 2,365 px² reference-only). Surface form and detail, not scale or silhouette
frame, are where the build departs from the concept.