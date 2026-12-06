# Village scene — staged build recipe (from `chrome_omgfdtt5Ly.png` concept)

**Date:** 2026-12-06
**What was run:** nine staged bpy constructors (`work/scene/01…10`, git-ignored) through the
DSH Blender MCP bridge, each checkpointed to
`C:\Users\Bluze\AppData\Local\hermes\cache\scratch\scene_village\*.blend` and reviewed with an
EEVEE render frame inspected against the concept; a fresh-eyes critic scored the build on the
concept-target-visual-gate ladder; fixes applied in stages 09/10; soft-edge pass (angle-limited
bevels + smooth-by-angle + weighted normals) in stages 07/08.
**Result:** 300+ object stylized village blockout matching the concept layout (house centre-left,
river right with waterfall/bridge/waterwheel, dock + boats, sheep yard left, pines, snowy ridge).
Final frame: `...\scene_village\render10.png`.

**Visual-gate ledger (independent reviewer, gated ladder 0-10):**
| Round | comp | light | mat | detail | Cause / fixes applied |
|---|---|---|---|---|---|
| 1 | 4 | 3 | 4 | 5 | Frame too high/far; bridge + wheel relocated upstream and defaced; flat cool light; palette desaturated ~40-60%; wheel = plank; dock off water. → stages 09/10: bridge mid-river with boat under arch, wheel enlarged on cottage wall with protruding paddles + radial face planks, dock to water edge, camera lower/tighter, warm front-left key, palette retint warm+saturated, ridge widened and raised, mid-distance pines right. |

**Plateau (recorded, concept unchanged):** house still dominates the left frame vs the concept's
wider village read; sky band renders pale grey rather than the concept's warm storybook sky;
boat under the bridge arch is occluded from the review angle; MOUNTAIN and SNOW materials are too
close in value so snow caps read as bare peaks. Remaining work is framing/sky/material-separation,
not layout.

**Reuse when:** any from-concept scene build in this workshop: copy the stage-script pattern
(numbered sequential constructors + per-stage checkpoint + render-frame review), and keep the
critic ledger public per the visual-gate skill.

**Known limits:** blockout-grade (no UVs/textures/bakes); opaque slab water; single review camera;
bevel modifiers live and tunable per object.