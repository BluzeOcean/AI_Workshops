---
name: rb2d-op-build-mesh-weights
description: Use when giving Rigby2D slots dense, smoothly weighted deform meshes — generates a triangulated mesh from each layer's alpha and binds it to a chosen set of bone chains with distance-based skinning, so hair bends along its strand, a skirt swings from the waist and a sleeve creases at the elbow. Runs Rigby2D's own generateMesh and autoWeights so the result is ordinary editable rig data. Also re-binds slots to their bones, which is free once a layer is weighted. Skip for the hierarchy build, the animation, or projects that only need rigid (unweighted) attachments.
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# rb2d-op-build-mesh-weights — dense meshes, smooth weights

A rig is only as good as its binding. This skill turns each flexible layer
into a dense triangle mesh whose vertices are weighted to the bones it should
follow, so deformation is a continuous bend rather than a rigid rotation.

## Step

```bash
node scripts/mesh_tool.mjs --rigby <checkout> --project rigged.rigby \
    --spec references/example-mesh-spec.json --out rigged_meshed.rigby
```

The tool prints a per-layer report: vertices, hull size, triangles, how many
vertices each bone influences, and the mean number of influences per vertex.
**A mean around 1.5–2 for a two-bone layer and 3–4 for a multi-bone layer is
the healthy range** — at 1.0 the layer is rigid, and above 4 the deformation
smears.

## What the tool actually does

It drives Rigby2D's own code:

| Function | What it gives |
| --- | --- |
| `generateMesh(alpha, options)` | the alpha outline -> a triangulated mesh |
| `autoWeights(points, bones)` | distance-based weights, sharpened so the nearest bone dominates |
| `Pose.worldVertices` | where the attachment's vertices are now |
| `fitAffine` (the editor's own) | image pixels -> world space |

**Nothing is reimplemented.** The result is ordinary Rigby2D rig data that the
editor can open, the MCP tools can read and the exporters understand.

### Vertex placement

The editor's convention (`core/pose.js quads()`):

```
image pixel (px,py) -> uv (px/W, py/H) -> attachment-local (px - W/2, H/2 - py)
                     -> apply(boneWorld * attachmentOffset)
```

The image-pixel-to-world map is recovered from the attachment's existing
corners with a least-squares affine fit, so the attachment is replaced **in
place** and the artwork does not move.

### The weight format

Each vertex carries a list of influences:

```js
weights[i] = [ { bone: 34, x: -50.9, y: -131.9, weight: 1.0 }, ... ]
```

`x` and `y` are the vertex position **in that bone's local space**, which is
what lets the runtime deform it:

```
worldPos = sum over influences of  boneWorld * localPos * weight
```

The tool writes the local positions by inverse-transforming the world
position it computed.

## Choosing the bones per layer

The `bones` list is the layer's deformation story:

| Layer | Bones | Result |
| --- | --- | --- |
| hair strand | the strand's 3 bones | the strand bends along itself |
| blouse | spine_lower, spine_upper, chest, ribbon_bow ×3 | the torso stretches with the breath and the bow lags |
| skirt | skirt_front ×4, skirt_left ×3, skirt_right ×3 | the skirt swings from the waist |
| sleeve + hand | upper_arm, forearm, hand | the arm creases at the elbow |
| sock | thigh, calf | the leg bends at the knee |
| eye white | eyes_*, pupil_* | the eye scales for a blink |

**One layer can carry several chains.** The bangs layer contains the centre
bangs and the side locks; listing the centre, left, right and side-lock
chains makes the distance-based weights split the layer between them by
position, which is exactly what the strands should do.

## Options that matter

| Option | Effect | Note |
| --- | --- | --- |
| `points` | outline vertices | 40–60 for hair and cloth, 12–24 for small features |
| `interior` | `none` / `low` / `medium` / `high` | how many interior points per area; `high` for cloth |
| `minAngle` | degrees | interior points are added until no triangle is thinner; 15–20 bends smoothly |
| `expand` | pixels | the shape is grown before it is traced, so the outline never cuts into the art |
| `threshold` | alpha 1–254 | what counts as solid |
| `holes` | trace inner contours | a ring stays a ring |
| `islands` | `largest` / `merge` / `split` | what to do with several shapes in one layer |

### Two traps

**Holes break the binary `.skel` export.** A mesh with an inner contour has
a triangle count that is not `2 x vertices - hull - 2`, and the binary
export refuses it. JSON export is fine. If you want `.skel`, keep `holes`
false and accept that a ring gets spanned by the mesh.

**`expand` grows the outline.** The default of 2 pixels puts the mesh
boundary just outside the artwork, which is what you want (the outline never
cuts into the art) but it means the bounding box grows by a couple of pixels.
Those extra triangles sample transparent image pixels, so nothing renders
there.

## Re-binding slots

`slotBone` in the spec moves a slot to a different bone. For a **weighted**
mesh this is free: the mesh is placed by its weights, so the slot's bone does
not move it. For an unweighted attachment it moves the artwork — so re-bind
only after the layer has been meshed, which is what the tool does.

## Verifying

```bash
node bin/rigby.js validate rigged_meshed.rigby
node bin/rigby.js pose rigged_meshed.rigby --json
```

The bounds must not change when a layer is meshed — a mesh that moved the
artwork means the pixel-to-world mapping is wrong. Compare the bounds before
and after; they should match to within the `expand` margin.
