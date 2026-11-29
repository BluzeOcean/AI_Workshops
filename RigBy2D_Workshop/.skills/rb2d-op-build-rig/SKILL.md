---
name: rb2d-op-build-rig
description: Use when rigging a layered PSD into a 2D skeleton with Rigby2D — imports the PSD, runs AutoRig with role and side corrections so each layer lands on the right body part, then builds a specific named bone hierarchy (a spine chain, face attachments, multi-bone hair strands, arm and leg chains, clothing chains) from a declarative spec in which every bone's world position and parent are stated explicitly, so the artwork never moves. Also covers renaming slots and images so the exported atlas is portable. Skip for the mesh and weight pass, the animation, or the environment setup.
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# rb2d-op-build-rig — layered PSD to a named bone hierarchy

Rigby2D's AutoRig gives you a skeleton in one step, but with its own bone
names and its own idea of which layer is which body part. This skill keeps
AutoRig's joint placement (it works) and replaces everything above it: the
names, the hierarchy and the parents.

## Steps

```bash
# 1. import the PSD and run AutoRig with corrections
node scripts/import_autorig.mjs --rigby <checkout> --psd layers.psd \
    --out work.rigby --roles references/example-roles.json \
    --sides references/example-roles.json --meshes all --ik true

# 2. build the target hierarchy
node scripts/rig_build.mjs --rigby <checkout> --project work.rigby \
    --spec references/example-spec.json --out rigged.rigby
```

`import_autorig.mjs` also prints `detect_parts` for the imported file — the
**pre-override** guesses, which is the list of layers whose roles are worth
checking.

## The spec is the whole rig

```json
{
  "renames": { "hip": "hip_pelvis", "upperarm_l": "upper_arm_L" },
  "drop":    ["ik_hand_l", "ik_foot_l"],
  "bones":   [ ["name", "parent", worldX, worldY, worldRotation, length], ... ]
}
```

Every bone in `bones` is created if missing, re-parented to its stated parent
and placed at its stated world transform. Write the table **parent-first**.

### Why world positions and not local offsets

A rig spec written in local offsets is fragile: change a parent's length and
every child silently moves. Stating the world transform of every bone makes
the rig reproducible — the same spec always produces the same skeleton — and
makes it obvious when two bones would overlap.

The builder applies the table parent-first, so a parent's final transform is
known before its child is placed, and a bone that was at world (x, y) before
the rebuild is at world (x, y) after it. **The artwork does not move.**

### Measuring the spec

The world positions come from the artwork, not from guesswork. Read them out
of the project with the editor's own pose evaluator:

```bash
node bin/rigby.js rig work.rigby          # bone hierarchy and setup poses
node bin/rigby.js pose work.rigby --json  # world transforms and bounds
```

`scripts/measure_layers.mjs` in the tools folder of this workspace prints the
world-space geometry of every slot, which is how the chains in the example
spec were placed — the bow chain, for instance, sits on the measured centre of
the yellow bow pixels.

## AutoRig corrections

AutoRig identifies each layer from its name or its position, and gets some
wrong. The `roles` map fixes them:

| Layer | AutoRig guesses | Correct role |
| --- | --- | --- |
| `handwear-r` | `extra` | `arm` |
| `topwear` | `extra` | `torso` |
| `eyewhite-r` | `extra` | `eye` |
| `irides-r` | `extra` | `pupil` |
| `footwear-r` | `leg` | `foot` |

The vocabulary is fixed: pupil, brow, eye, mouth, nose, ear, jaw, hair, neck,
forearm, upperarm, hand, thigh, shin, foot, arm, leg, tail, wing, pelvis,
head, torso.

## Renaming slots and images

Slot and image names with spaces are legal in Rigby2D but break third-party
Spine runtimes that split a region line on whitespace. `rename_slots.mjs`
renames a slot, its attachment and its image together:

```bash
node scripts/rename_slots.mjs in.rigby out.rigby "back hair=back_hair,front hair=front_hair"
```

**The slot's `attachment` field points at its attachment by name** — renaming
the attachment without updating that reference leaves the slot pointing at
nothing, and the layer silently disappears from the render. The script
updates both.

## Gotchas

- **Renaming a bone does not break the IK constraints** — the constraint data
  refers to bones by index, and a rename leaves the index alone. **Re-parenting
  does**, because it reorders the bone list; Rigby2D's `reparentBone` remaps
  the constraints for you, but only if you go through it.
- **`drop` the IK helper bones if you are animating with forward
  kinematics.** An IK constraint overrides the keys on the bones it drives,
  so an arm you key directly will not move as keyed.
- The `root` bone sits at the artwork's bottom centre, which is the origin
  the whole rig is measured from.
- AutoRig's `bottomwear` (a skirt) lands on the pelvis bone. That is correct —
  `pelvis` has `skirt` among its synonyms — but a skirt that should sway on
  its own needs its own chain, which the spec provides.
