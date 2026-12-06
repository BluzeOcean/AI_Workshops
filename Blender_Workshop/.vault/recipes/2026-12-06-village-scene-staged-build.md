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
| 2 | — | — | — | — | User-requested polish (stages 11-13): higher-poly hero props (12-stave barrels with hoops, sheep with legs), detail geometry (thatch courses seated on roof slopes, bridge/dock deck planks, window shutters, 60 grass tufts), bevel segments 2→3, procedural textures on 19 material families (plank grain, thatch, voronoi stone/cobble, plaster, water, wool, foliage), Nishita-style gradient sky (SINGLE_SCATTERING on 5.3), aerial haze volume, exposure balanced (sky bg 0.12, -0.2 EV). Read13: textured, higher-poly, same scene type. |
| 2 residual | — | — | — | — | Bridge/dock planks still splay past deck edges; wheel face spokes still read as a shell from the review angle; mountains render near-white under haze; sheep bodies read as faceted eggs from high angles. Recorded, not fixed — diminishing returns at blockout fidelity. |
| 3 | — | — | — | — | User rejected the procedural stripe/noise textures ("your textures are bad"). Route: 10 painted tileables generated with MOSS-Image (ComfyUI_Workshop, 8-step, 512x512, one model load — local VRAM was the constraint, ~5.4 GB free) applied via triplanar BOX projection (stage 14); mapping scales fixed per family (thatch 0.8, masonry 0.8, ...). Read14: masonry/cobble/wood/pine/rock/foliage read at believable scale. Residual: thatch rows minify on the pitched roof under triplanar blend; sheep and water remain flat colour. |
| 4 | — | — | — | — | Thatch-on-slopes fixed with per-face smart-project UVs + UV-mapped VS_THATCH (stage 15, 15 objects); wool-fleece and stylized-water tileables (set2) applied to sheep/river (stage 16) — sheep read woolly, water reads painted. Mech thread: rebuilt via build_mech_a/f/c/d after fixing f's first-station None-span crash (nearest-span fill + material guard) and cyl()'s yaw-vs-rot positional trap; rust-orange/dark-metal tileables + vent/knee/backpack greebles; mech staged at x=+80 on its own grass pad (render17). Residual: head occluded by pauldrons from hero angle; arm paint reads near-flat at distance; IoU gate meaningless while village shares the scene (mesh_px = full frame). |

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