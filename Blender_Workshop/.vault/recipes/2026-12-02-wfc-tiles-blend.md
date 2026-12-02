# WFC tiles.blend — data-API build for the IronPath WFC mock

**Date:** 2026-12-02
**What was run:** Headless Blender 5.3 MCP extension on port 9878 (the shipped CLI
`blender_mcp` is NOT registered — the extension ships but is not enabled, so
`--command blender_mcp` fails; load it manually in a Python script and call
`cli.cli_execute(["--host","127.0.0.1","--port", <port>])`). Tiles were built inside
the MCP session (`exec(open(path).read())`), not from a saved script file.

**How it worked (verified):**
- `--background --online-mode --python <script>` sets `bpy.app.online_access=True`.
- The MCP server speaks null-byte-delimited JSON over TCP: request
  `{"type":"execute","code":"...","strict_json":true}`; response ends with `\0`.
- Execute namespace starts with `result = {}`; code must do `import bpy`.
- Mesh creation in 5.3: no `from_verts`/`from_loops` — use
  `mesh.from_pydata(verts, [], quads)` (faces are vert-index quads) then `validate()`
  and `shade_flat()`.
- Objects: `bpy.data.collections.new(name)` + `scene.collection.children.link(col)`;
  `col.objects.link(obj)`; `obj.location = (x, y, z)` — scene is Z-up.
- Scene camera: `scene.camera = obj_cam` before rendering, or EEVEE fails with
  "Cannot render, no camera".
- Per-tile renders: hide all other tile collections
  (`col.hide_render = True`) then render, restore afterwards.
- Engine: `scene.render.engine = 'BLENDER_EEVEE'` in 5.x (not BLENDER_EEVEE_NEXT).

**Result:** `V:\04_Projects\WFC_Mock\assets\tiles.blend` — 9 tiles
(grass, road-on-grass, shallow, deep, elevated/2nd-level, slope E/S/W/N), each
in its own collection (`Tile_<name>`), 5–7 meshes per tile, flat-shaded, with a
showcase render + one closeup render per tile in `assets/tiles/renders/`.

**Height revision (2026-12-02, user feedback):** the 2nd-level elevated tile was too thin.
Now the base spans z=-1..+3 (4.0 thick, 3.0 visible above ground — ~1.9x a regular troop
body height, where the game's regular squad body is ~1.35*1.15≈1.55). Slopes rise 0→3
to meet the terrace; lip sits at z=3.08. The elevated tile now reads correctly in the
per-tile render.

**Reuse when:** re-building WFC terrain tiles for the IronPath mock — reuse
the same data-API sequence (Z-up scene, `from_pydata` quads, flat shading,
per-tile hide-render closeups). The shipped MCP extension requires manual
loading (see above); port 9876 is taken by the DSH bridge and 9877 by the
agent's MCP server, so pick a free port (9878 worked).

**Known caveats:** the showcase render's framing at fov 34/(0,-8,34) gives a
readable top-down grid but slightly stacked perspective; per-tile closeups
are clean. Elevated tile reads as a tall grey base with a teal/green turf cap.
