# 2026-12-06 — modular kit round 2 (fantasy town street)

User verdict on round 1: "looks ok, but a lot of pieces scattered across the
scene, making it non usable for game ready assets." Proposed workflow: identify
each modular object, model each individually off-camera on a palette grid, then
recreate the scene by copying those root objects into the camera view. If it
works, forge it as a skill. Reference:
`C:\Users\Bluze\Downloads\Gemini_Generated_Image_ebocdaebocdaeboc.jpg`.

## Gate ledger

| Round | What happened | Verdict |
|---|---|---|
| 1 | Kit A: 8 architecture modules (houses, towers, cathedral, aqueduct, bridge) packed + origin-fixed on palette grid (`20_kit_a.py`). | Coherent, but cathedral tips were flat cylinders and aqueduct arches were tilted slabs; fixed with cone tips + barrel vaults. |
| 1b | Kit B: 22 street/props/nature/character modules (`21_kit_b.py`); 30 modules total on a tightened grid over an extended grass pad. | All assets grounded and coherent; palette review passed. |
| 2 | Assembly: 92 linked copies placed per the reference composition (`22_assemble.py`); street, flanking houses, towers, cathedral, props, NPCs, airship. | Composition reads as the reference scene type. Faults: open gables, blown-out emissives, hidden aqueduct/waterfall. |
| 2b | Fixes (`23_fix.py`, `24_fix2.py`, `25_rebuild_houses.py`): gable prisms, emission 1.2→0.5, module repositioning. First gable attempt joined while the source sat on the palette grid and baked a ~95 m local offset (floating slabs); houses rebuilt at origin to undo it. | Houses closed and grounded; cobble mapping scale 0.6 so the street reads as cobbles at distance. |
| 2c | Final polish (`26`): filler props, beige airship darkened. `render26_final.png` passes. | Workflow proven → skill `modular-kit-palette`. |

## Residuals (recorded, not fixed)
- Spiral-tower steps read as floating tabs at hero angle.
- Aqueduct reads as a flat wall from the street angle (barrel vault hidden).
- Street cobble texture is procedural-tileable, not the reference's hand-painted
  irregular setts; acceptable at blockout fidelity.

## Round 2b — user audit (three cameras + logic check)
User screenshots from two extra viewport angles showed: houses crowding the
street, curbs lying crosswise, and loose gable prisms in the field. Root causes
and fixes:
- **Stale mesh datablocks**: instances kept the pre-rebuild mesh (stray gable
  verts at local y≈+50..95) while the palette showed clean rebuilt meshes.
  Relinked all `pl_house_*` instances to `kit_<mod>.data` (8 instances).
- **Curbs crosswise**: rotated all `pl_curb_*` instances 90° to run along the
  street axis.
- **Corridor**: vertex-based bbox check (bound_box is cached and lied) flagged
  one house overhanging the street edge at (-4,48); nudged to (-6.5,48).
  Final check: zero violations.
- **Cameras**: added `SCENE_CAM_B` (side, (-30,-2,5.5)→(0,16,3)) and
  `SCENE_CAM_C` (elevated 3/4, (26,-6,16)→(0,18,2)); three-angle renders
  `render28_hero/side/top.png` all pass: corridor clear, no strays, palette
  outside the field.
Skill updated: three-camera gate + logic-check procedure + two new pitfalls
(stale mesh relink, cached bound_box); `scripts/logic_check.py` added.

## Why the join-at-origin rule exists
`bpy.ops.object.join()` bakes every selected object's WORLD transform into the
active object's local space. Joining a new part while the module source sits on
the palette grid (≈100 m from the world origin) therefore stores the part ~100 m
away in local coordinates; every instance then renders a floating slab. Rule:
move the source to the origin, join, origin-fix, re-park (see
`.skills/modular-kit-palette/SKILL.md`, Pitfalls).