# A space in an atlas region name breaks third-party Spine runtimes

**Status:** active
**Date:** 2026-11-17
**Symptom:** Rigby2D's own viewer rendered the exported character correctly, but a
third-party Spine runtime failed to load or drew the wrong regions — with no error
message from Rigby2D at any point.
**Cause:** some Spine runtimes split a region line in the atlas on **whitespace**, so
a slot named `back hair` becomes two broken regions instead of one.
**Fix:** rename the slots to contain no spaces **before** exporting — `back hair` →
`back_hair`, `front hair` → `front_hair`. Use `rename_slots` from
`.skills/rb2d-op-build-rig/scripts/`, and confirm the names in the exported `.atlas`.
**Applies when:** exporting to any runtime other than Rigby2D's own — a game engine,
a web player — and whenever a slot name is derived from a human-readable label.
