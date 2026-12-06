# 2026-12-06 — modular-kit round 2 review: what worked, what cost us

Verdict on the workflow (kit palette off-camera → linked-instance assembly →
three-angle logic gate): **it works and it is the right shape for game-ready
blocks.** 30 modules, 92 linked instances, object count flat as the scene
grows, selection = whole prop. Keep it; the gate catches what eyes miss.

What cost time, in order of pain:
1. **Joining while the source sat on the palette grid.** `object.join()`
   bakes world transforms into the active object's local space, so joining a
   new part ~100 m from the origin stored it 100 m away in local coords and
   every instance grew a floating slab. Rule now in the skill: move source to
   origin, join, origin-fix, re-park.
2. **Stale mesh datablocks after a rebuild.** `src.copy()` shares the mesh at
   copy time; rebuilding the source created `.001`-named datablocks while the
   instances kept the old mesh — stray verts survived in the scene while the
   palette looked clean, and `o.bound_box` (cached) hid it from the first two
   logic checks. Rule: relink `o.data = src.data` after any rebuild; compute
   bboxes from vertices, never bound_box.
3. **Gating on one camera.** The hero angle passed while curbs lay crosswise
   and a house overhung the corridor; two extra viewport angles (user's) found
   both. Three named cameras + `logic_check.py` is now mandatory.

What to do first next time: build every kit module **at the origin** and only
place it on the palette grid after pack+origin-fix; run `logic_check.py`
immediately after the first assembly, not after the visual polish; set up the
three cameras before placing a single instance so composition is judged in
place.

Unresolved by design (blockout fidelity): spiral-tower steps read as tabs,
aqueduct reads flat from street level, cobbles are procedural tileables not
hand-painted setts.