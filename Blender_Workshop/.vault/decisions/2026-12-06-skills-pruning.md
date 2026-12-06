# Pruned the vendored Blender skill set: 133 → 67

**Date:** 2026-12-06

**Decision:** audit and prune `.skills/` after a full inventory of all 133 vendored skills
(fronmatter, file counts, script imports, MCP tool references, version pins, Windows
compatibility). 66 deleted, 67 kept.

**Rules applied:**
1. **Cross-pack duplicate** — where an executable (script-backed) skill covers the same
   topic, the prose duplicate goes. EL4CTEO's script-backed set (tested on 5.2/5.3) and
   colinurbs/oh-ashen/MartinRapcan are the survivors; arjun988's prose twins were cut.
2. **One skill per visual language** — near-synonym flavor packs consolidated (manga≈anime,
   cartoon/chibi/comic≈anime/hand-painted, vector≈minimalist, 8/16-bit≈visual-console-eras,
   five horror sub-packs≈horror-style+indie-horror-aesthetics, five mood packs→two).
3. **Windows compatibility** — `game-vfx` deleted: top-level `import fcntl` fails on import
   here. `game-asset-modeling`/`game-ui` keep fcntl in function-local lock helpers only;
   main flows work, lock paths are unix-only.
4. **Generic role playbooks** — prop/character/creature/environment/vegetation/vehicle-artist
   and character-archetypes cut: covered by topic skills + `reference-modeling`.
5. **Genre packs (13)** cut: thinnest prose (0.6–0.9 kB), overlap style/mood packs.

**Deleted (66):** animation, rigging, hair-groom, cloth-sim, physics-sim, retopology,
uv-workflow, materials, texture-workflow, lighting, rendering, lookdev, geometry-nodes,
procedural-modeling, sculpting, qa-review, scene-assembly, set-dressing, asset-optimization,
lod-pipeline, collision-proxy, export-pipeline, unity-export, unreal-export, godot-export,
hard-surface, blender-modeler, blender-director, voxel-style, stylized-style, prop-artist,
character-artist, creature-artist, environment-artist, vegetation-artist, vehicle-artist,
character-archetypes, genre-action-combat, genre-card-party-idle,
genre-metroidvania-roguelike, genre-narrative-vn, genre-open-world-sandbox,
genre-puzzle-platformer, genre-racing-sports, genre-rpg, genre-shooter, genre-soulslike,
genre-stealth, genre-strategy-sim, genre-survival, brutalist-mood, dream-surreal-mood,
dream-weirdcore-style, analog-found-footage-horror, body-horror-style,
cosmic-eldritch-horror, folk-horror-style, mascot-puppet-horror, manga-style, cartoon-style,
chibi-style, comic-book-style, vector-style, retro-8bit-style, retro-16bit-style, game-vfx.

**Kept (67):** all 28 EL4CTEO script-backed skills; reference-modeling, game-asset-modeling,
game-animation, game-ui (colinurbs); concept-target-visual-gate,
blender-staged-scene-construction, blender-mcp-isolated-sessions, blender-rig-verification,
voxel-diorama-blender (oh-ashen); blender (MartinRapcan); and arjun988's unique-coverage
prose: archviz, camera-cinematography, compositing, vfx-fx + the flavor/world packs listed
in `.skills/README.md`.

**Known caveats recorded in the README:** some prose skills mention MCP tool names from
other servers (`get_objects_summary`, `get_screenshot_of_area_as_image`) that the DSH
bridge does not provide — substitute `execute_code` / `get_viewport_screenshot` /
`get_scene_info` / `get_object_info` at use time.

**Applies when:** re-vendoring or updating packs; when an agent picks a skill for a task;
when auditing why a skill is missing.