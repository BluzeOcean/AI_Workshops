# Bone translate is in the parent's frame; bone scale is along its own axes

**Status:** active
**Date:** 2026-11-17
**Symptom:** a bone keyed to move "up" or "down" moved sideways, or a bone scaled to
lengthen moved horizontally instead. The artwork slid rather than the rig moving.
**Cause:** the two channels use different frames. `translate` is expressed in the
**parent's** frame; `scale` is expressed along the **bone's own** axes. A spine bone
points up, so its "vertical" scale is its `x` (length) axis — not `y`.
**Fix:** when a bone must move along its own length, use the bone's local `x`. When it
must move relative to the parent, use `translate` in the parent's frame. Guessing
"y means up" is what produces the sideways motion.
**Applies when:** authoring or editing any bone key — a spine chain, a hair strand,
a limb — or when a rig that should bend instead shears.
