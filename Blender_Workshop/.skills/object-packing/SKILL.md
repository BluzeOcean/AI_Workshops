---
name: object-packing
description: Pack component meshes into one mesh per logical prop and re-center each origin. Use after staged builds create props from parts, or when object count/selection matters.
---

# object-packing

Pack many component meshes into one mesh per logical prop, so selecting a
barrel selects the whole barrel instead of one stave.

## When to use
- After any staged build that created props from parts (barrels = staves +
  hoops + lid, sheep = body + head + legs, house = plinth + floors + roof,
  mech = masses + greebles).
- Any time object count matters (viewport, selection, export, game-asset QA).

## Workflow
1. **Inventory first.** List `o.name for o in bpy.data.objects if o.type=='MESH'`
   and cluster by name prefix. Components follow `<prop>_<index>_<part>`
   (`vs_y_barrel_0_st3`, `vs_s_leg0_...`). Grouping is regex-driven; if names
   drift from the convention, fix the naming or the regex — do not hand-join.
2. **Write/extend the rule table.** `work/scene/18_pack.py` carries
   `group_key(name)` (regex → logical group) and `friendly(key)` (group →
   final object name). One entry per prop family. Props that are already
   single objects (boulders, grass tufts, mountains) must return `None` so
   they are left alone.
3. **Dry run.** `PACK_DRY = True` prints group sizes without joining. Sanity
   check: every group size matches the part count you expect (barrel = 15,
   sheep = 10, ...). A group of 1 means the regex missed parts; a group of
   hundreds means it swallowed unrelated props.
4. **Checkpoint before joining.** Joining is destructive to object structure
   (not to geometry): save `<stage>_pre.blend` first.
5. **Join.** For each group: apply modifiers on every member first
   (`bpy.ops.object.convert(target='MESH')`) — a join keeps modifiers only on
   the active object and silently drops the rest. Then select members, set
   active, `bpy.ops.object.join()`, rename the result to the friendly name.
6. **Fix origins.** A join leaves the merged object's origin wherever the
   active component's origin was — often a corner or the world origin, which
   makes transforms and gizmos behave wrong. For every packed prop run
   `bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')` with
   that object active and selected, so the origin sits at the geometry center.
7. **Verify by selection, not by eye.** After packing, assert that part names
   are gone and the logical name exists:
   `bpy.data.objects.get("barrel_0")` and no object starts with
   `vs_y_barrel_0_`. The user's acceptance test is: click a barrel in the
   viewport and the whole barrel highlights. Then verify origins: for each
   packed prop, `(obj.matrix_world.translation - bbox_center).length` must be
   ~0 m; a non-zero value means the origin pass missed it.

## Pitfalls
- `bpy.ops.object.join()` needs an active object and a selection; in headless
  MCP runs set both explicitly (`view_layer.objects.active`, `select_set`).
- Materials survive a join as multiple slots on the merged object — that is
  correct; do not "clean up" slots afterwards or per-part tints are lost.
- Objects with different origins join fine (join bakes world transforms), but
  an empty/camera in the selection breaks the op — filter `o.type == 'MESH'`.
- Packing is one-way: keep the pre-join checkpoint or re-run the stage
  scripts (they are re-runnable) to get components back.
- `origin_set` is an operator: it needs the target object active AND selected
  in the same context as the join does. Running it on the wrong active object
  silently fixes the wrong prop.

## Entry point
`work/scene/18_pack.py` (workshop scene tree), run through the Blender MCP
`execute_blender_code` tool.