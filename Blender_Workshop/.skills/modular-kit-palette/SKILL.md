---
name: modular-kit-palette
description: Build a modular asset palette off-camera, then assemble the scene from linked copies. Use when a reference image needs reusable game-ready props instead of scattered components.
---

# modular-kit-palette

Game-ready workflow: identify every repeatable object in a reference, model each
one once as a single-mesh module on an off-camera palette grid, then compose the
scene by placing linked copies of those modules. Selecting anything in the
finished scene selects the whole prop; adding instances costs no new mesh data.

## Workflow
1. **Inventory the reference** into module families (house types, roof parts,
   road tiles, barrels, trees, lamps, NPCs, background landmarks). Note counts
   and where each appears. This list is the kit.
2. **Clear the scene** except camera and sun.
3. **Model each module off-camera** on a palette pad (grass box) in a grid,
   rows ≥10 m apart, out of the hero camera's frustum. Name every component
   `kit_<module>__<part>` (double underscore separates module from part).
4. **Pack and origin-fix** with the `object-packing` skill: its `group_key`
   maps any `kit_*` name to `name.split("__")[0]`, so each module joins to one
   mesh; then `origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')`.
5. **Review the palette render** per asset before assembling. Fix broken or
   floating parts now — assembly multiplies every defect.
6. **Assemble from copies.** `inst(mod, x, y, yaw, scale, z)` (see
   `scripts/kit_helper.py`) does `src.copy()` — shared mesh data, linked
   instance — sets location/rotation/scale from the reference composition.
   Instance z must be `src.location.z * scale` so the base sits on ground.
7. **Three camera angles, then a logic check.** Keep `SCENE_CAM` (hero),
   `SCENE_CAM_B` (side, down the street from outside the building rows) and
   `SCENE_CAM_C` (elevated 3/4 over the whole field). Render all three and run
   the checks below from each angle, not just the hero:
   - **Corridor clearance:** for every placed instance, compute the world bbox
     from `o.matrix_world @ v.co` over `o.data.vertices` (never `bound_box` —
     it is cached and lies after mesh edits). Flag anything whose bbox
     intersects the road corridor (street half-width plus sidewalk margin)
     below head height. Houses, stalls and crates belong on the sidewalks;
     only road tiles, decals and street furniture may enter the corridor.
   - **Orientation sanity:** linear props (curbs, rails, fences) must run along
     the street axis, not across it.
   - **No strays in the field:** every mesh object in open grass must be an
     intentional instance; loose roof slabs or gable prisms lying on the ground
     mean a join or a mesh relink went wrong.
   - **Palette outside the field:** the spare-module grid and parked kit
     sources must sit outside all three cameras' frustums; if a spare module is
     visible in a town render, it is either a palette leak or an un-joined part.
8. **Verify twice:** palette review (step 5) and the three-angle composition
   renders compared against the reference. Acceptance: clicking any instance
   selects the whole prop, object count stays flat as the scene grows, and the
   logic check reports zero corridor violations and zero strays.

## Pitfalls
- **Joining while the source sits on the palette grid bakes the palette offset
  into local space**: the body and the newly joined part end up ~100 m apart in
  local coordinates and every instance shows floating slabs. Move the source to
  the origin, join, origin-fix, then re-park it.
- **Single-part modules never get joined**, so they keep their `kit_<mod>__<part>`
  name. `inst()` must fall back to a prefix lookup, not a direct key.
- **After any mesh edit, resync instance z**: `o.location.z = src.location.z * o.scale.z`.
- **Emissive strength ≥1 blows out to white** under a strong sun; glow decals
  (runes, crystals, lamp heads) want ≤0.6.
- **Texture minification**: cobbles or foliage finer than ~0.3 m average to flat
  color at street distance. Set mapping scale so features stay readable.
- **Close gables with a triangular prism part** (triangle in Y-Z, thin in X) at
  each roof end; open roof ends read as holes from the street.
- **Rebuilding a module does not update existing instances.** `src.copy()`
  shares the mesh datablock at copy time; after a rebuild the source points at
  a new datablock (`.001`-suffixed name collision) while instances keep the
  stale one, so stray vertices survive in the scene while the palette looks
  clean. After any module rebuild, relink: `o.data = src.data` for every
  `pl_<mod>_*` instance. Verify by comparing `o.data.name` against the source.
- **`o.bound_box` is cached.** After direct mesh edits it reports the old
  bounds; compute world bboxes from vertices (`o.matrix_world @ v.co`) when a
  logic check must be trusted.

## Entry point
`scripts/kit_helper.py` (builders, gable, join-at-origin, inst) plus the
`object-packing` skill for packing/origins. Stage scripts from the round-2
village work (`work/scene/20_kit_a.py` … `22_assemble.py`) are the reference
implementation.