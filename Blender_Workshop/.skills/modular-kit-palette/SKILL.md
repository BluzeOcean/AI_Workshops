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
7. **Verify twice:** palette review (step 5) and a composition render compared
   against the reference. Acceptance: clicking any instance selects the whole
   prop, and object count stays flat as the scene grows.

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

## Entry point
`scripts/kit_helper.py` (builders, gable, join-at-origin, inst) plus the
`object-packing` skill for packing/origins. Stage scripts from the round-2
village work (`work/scene/20_kit_a.py` … `22_assemble.py`) are the reference
implementation.