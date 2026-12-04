# Ember Vale model pipeline — headless procedural RTS models, validator-gated glTF export

**Date:** 2026-12-04
**Blender:** **5.3.0**, at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
The version is **resolved at run time, never pinned** (scan
`C:\Program Files\Blender Foundation\Blender *\blender.exe`, ask each for `--version`, take the
highest version *tuple*). The API facts below were verified against **5.3.0**; a trick that works
on 5.3 can fail on 5.4/6.0, so re-probe before trusting one.

**What was run:**

From the game repo `V:\04_Projects\WC3_Mock`:

```powershell
npm run models
# = pwsh -NoProfile -File tools/blender/Invoke-ModelBuild.ps1
```

The launcher (`tools/blender/Invoke-ModelBuild.ps1`) resolves Blender, then runs:

```powershell
"<resolved blender.exe>" --background --factory-startup --python-exit-code 1 `
  --python tools/blender/build_models.py -- --out <outdir> [--only <model> ...] [--no-ao]
```

and afterwards, on the produced files:

```powershell
node tools/validate-glb.mjs <outdir>\ember_vale_models.glb <outdir>\build_report.json
```

The launcher **runs the validator itself** and throws `"Model validation failed"` on a non-zero
exit; it then writes the validator's `mask_path` back into `build_report.json`. A build that
passes Blender but breaks the conventions fails the run.

Launcher parameters (verified in `tools/blender/Invoke-ModelBuild.ps1`):

| Parameter | Default | Notes |
|---|---|---|
| `-OutDir` | `tools/blender/../../assets/models` | where the three artefacts land |
| `-Script` | `tools/blender/build_models.py` | the generator |
| `-Only` | — | → `--only <model>...`, build a subset |
| `-NoAo` | — | → `--no-ao`, skip the BVH occlusion bake |

Generator arguments after `--` (`tools/blender/build_models.py`): `--out` (**required**),
`--only` (nargs `*`), `--no-ao`.

**Model-kit approach** (all of it in `tools/blender/modelkit.py`):

- **Data API only, no operators, no context, no render engine.** Meshes are built with
  `me.from_pydata(...)` + `me.validate()`; objects and collections with `bpy.data.*.new(...)` +
  `.link(...)`. Primitives come from `bmesh.ops` (`create_cube`, `create_cone`,
  `create_uvsphere`) and are extracted back to plain `(verts, faces)` tuples.
  The kit's primitives: `box(size, loc, rot, bevel, taper)`, `cyl(r0, r1, h, loc, rot, segs, cap)`,
  `ball(r, loc, scale, segs, rings)`, `prism(profile, depth, loc, rot)`.
- **Naming:** one collection per model, one empty root named `<model>`, one object per part named
  **`<model>__<part>`**. The part mesh is authored relative to its pivot and the object is placed
  at the pivot (`obj.location = part.pivot`), rotation identity, scale one. The root's
  translation is zero, rotation identity, scale one.
- **Colour:** a mesh colour attribute named **`Col`**, type `FLOAT_COLOR`, domain **`CORNER`**
  (one value per face corner). `rgb = palette × occlusion × vertical gradient`; **the alpha
  channel is the team mask** — `0.0` = "this face takes the team colour", `1.0` = fixed colour.
  A team face stores the **grey shade only** (`r == g == b`) with alpha `0`, so the game can
  multiply it by the team colour.
- **Materials:** `mat_painted` (vertex colour → Principled `Base Color`) and `mat_glow` (unlit:
  vertex colour → `Emission Color`, `Emission Strength` 1.0). The validator also accepts
  `mat_team` as a fallback material, but the kit never produces it — the committed build reports
  `mask_path: "alpha"`, i.e. the mask really travels in `COLOR_0`.
- **Occlusion is a BVH ray-cast, not a render bake.** `BVHTree.FromPolygons` over the whole
  model plus a ground quad at `z = 0`; 12 directions (15°/45°/75° elevation × 4 azimuths) are
  cast per corner and cached per rounded corner + normal. Occlusion `= 1 − 0.72 × blocked/12`,
  multiplied by a vertical gradient `0.82 → 1.06`, clamped to `[0.22, 1.15]`. No render engine,
  no operator, no context is involved, so it runs identically headless.
- **glTF export options** (verified by introspecting
  `bpy.ops.export_scene.gltf.get_rna_type().properties` on 5.3.0):

  ```python
  bpy.ops.export_scene.gltf(
      filepath=path, export_format='GLB', export_yup=True, export_apply=True,
      export_animations=False, export_skins=False, export_morph=False,
      export_cameras=False, export_lights=False, export_extras=False,
      export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT',
  )
  ```

  `export_vertex_color` is the **enum** `'ACTIVE'` in 5.3 (the active colour attribute), *not* a
  boolean `True` as in older releases — an older boolean call raises a TypeError. `Col` is
  selected by setting `me.color_attributes.active_color` and
  `me.color_attributes.render_color_index = 0`.

**Result:**

Outputs land in **`V:\04_Projects\WC3_Mock\assets\models\`** (the launcher's default `-OutDir`):

| File | What it is |
|---|---|
| `ember_vale_models.blend` | the source scene, models laid out in a row at 8-unit spacing |
| `ember_vale_models.glb` | the export the game loads |
| `build_report.json` | `{blender, glb_bytes, models:{<model>:{kind, parts, tris, team_loops, height}}, mask_path}` |

The committed build is **14 models** (4 units, 4 buildings, 6 props), `glb_bytes` **689,944**,
`mask_path` **`"alpha"`**, validator `problems: []`. Source of truth in the game repo:
`tools/blender/modelkit.py` (the kit), `tools/blender/models_units.py` /
`models_buildings.py` / `models_props.py` (the models), `tools/blender/build_models.py` (the
registry and CLI), `tools/validate-glb.mjs` (the checker).

The game side consumes it by loading the `.glb`, tinting team-masked vertices
(`src/render/assets.js`: `teamColor * shade`, where the team colour is converted to **linear**
space the same way the kit converts the palette) and swapping `mat_glow` parts for a
`MeshBasicMaterial`.

**Reuse when:** you need a batch of small, hard-edged, team-tinted RTS models generated from
code — not sculpted by hand — and you want the export checked by a script rather than by eye.
The pipeline is deliberately *procedural*: every model is a function that adds primitives to
named parts, so a new model is a new function plus a registry entry.

**Known caveats** (each one cost time in the original build):

1. **`--only` overwrites the whole output set.** The export path is fixed
   (`ember_vale_models.glb` / `.blend` / `build_report.json` in `--out`), and `--only` filters
   the registry before building, so a partial build leaves a `.glb` containing *only* the subset.
   Build partials into a scratch directory (`-OutDir .verify/models`), never over the tracked
   assets.
2. **The glTF exporter merges *and splits* vertices.** A face-corner count in the report and an
   exported vertex count in the `.glb` are different numbers for smooth-shaded geometry: on one
   test sphere the report counted **112 masked corners**, the mesh had **26 unique vertices**
   before the export, and the exported `.glb` held **47 masked vertices**. The exporter merges
   vertices that share position, normal and colour, and splits corners whose *baked shades*
   differ (the occlusion and gradient shading gives neighbouring corners different values), so
   the count neither collapses nor grows by one rule. The validator therefore asserts
   *invariants* ("the mask survived", "the glb has no masked vertex the report does not know
   about"), not an exact match. Triangle counts stay exact — triangles are never merged.
3. **A green pipeline is not a correct model.** The `glow` part of five models was built without
   `glow=True`, so it used `mat_painted`; the validator only tested that the material was *in* an
   allowed set, so the whole build passed and the mistake surfaced only in a render. The checker
   now asserts the mapping (a part named `glow` must use `mat_glow`, and no other part may).
   Render once before calling a model done — see the lesson in `../lessons/`.
4. **The kit bakes occlusion into *every* part, glow included,** with a floor of `0.22`. A glow
   part deliberately placed in an enclosed spot (a flame inside a brazier bowl) comes out dark.
   The workaround is geometric: keep the glow geometry clear of what occludes it.
5. **`ball(r, segs, rings)` does not honour its nominal radius in X/Y** when no vertex lands on
   the equator — about `0.75 × r` at 6 segments / 3 rings. Use `segs=8, rings=6` for a head or a
   pauldron; 8/6 was measured to reach the full radius.
6. **`Material.use_nodes = True` is deprecated in Blender 5.3 and removed in 6.0.** The launcher
   always resolves the newest installed Blender, so a future 6.0 install breaks the kit's
   material helper until the node setup is rewritten.
7. **`material()` treats every name other than `mat_painted` as glow**, so a `mat_team` fallback
   would silently become an unlit emissive material. The kit never emits `mat_team` today.
8. **The export is not guaranteed byte-reproducible.** A fresh build was measured with identical
   surfaces but a different triangle order, so every rebuild leaves the tracked `.blend`/`.glb`
   dirty. The pipeline test also rebuilds into the tracked `assets/models` — running `npm test`
   dirties the tree.
9. **`build_report.json` is re-emitted by PowerShell's `ConvertTo-Json`**, so pivot arrays come
   out one element per line. Valid JSON, but not the generator's own formatting.
10. **The validator's conventions are a closed vocabulary.** A unit may only use
    `body, leg_l, leg_r, arm_l, arm_r, wing_l, wing_r, tail, leg_fl, leg_fr, leg_bl, leg_br`;
    a building must have exactly `body` and `glow`. An unknown `model.kind` silently disables the
    triangle budget, and the triangle budgets for the tree and the gold mine are hard-coded to
    specific model ids.
11. **`save_blend` moves every parentless object** and iterates `bpy.data.objects` in unspecified
    order; it sets `preferences.filepaths.save_version = 0` so no `.blend1` backup is written.
    Blender's Python also drops `__pycache__/` into the script folder — git-ignore it.
12. **The shared helpers `aim()` and `place()` live in `models_units.py`** but are used by the
    buildings and props modules too; they belong in `modelkit.py`.
