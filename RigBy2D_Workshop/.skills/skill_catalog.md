# Skill catalog — every skill in this workshop

**One row per skill.** Read the `When to use it` column and open the one that matches. Do
not read them all.

Naming: every folder is `<app>-op-<verb-noun>` — see the convention in
[`README.md`](README.md).

---

## Skills available now

**Nine skills**, forged from a real 2D character rigging job that ran end to end on
2026-11-14 → 2026-11-17: one anime illustration in, a 67-bone rigged and animated
character out. They are grouped below by the stage of the job they serve, so the catalog
reads as a map of the pipeline rather than a list.

| Skill | What it does | When to use it |
|---|---|---|
| **Reaching the app** | | |
| `rb2d-op-install-editor` | installs or repairs Rigby2D — the clone, `npm install`, the Windows release binary, the stdio MCP registration in a `.mcp.json`, and a live `initialize` + `tools/list` handshake to prove the server answers | Rigby2D is missing, its `node_modules` are broken, the MCP server will not start, or you need the 45 tools registered again |
| `see-op-setup` | installs or repairs See-Through — the clone, an isolated CPython 3.12 venv with the PyTorch CUDA build matching the local GPU, the pinned requirements, the `assets` link, and the three HuggingFace checkpoints, then verifies the stack imports and sees the GPU | See-Through is missing, the venv is broken or on the wrong Python, the weights are absent, or the GPU is not detected |
| **Assets and rigs** | | |
| `2drig-op-prepare-source` | produces a riggable source illustration — generates candidates with the `mmx` CLI, ranks them against measurable rigging gates instead of eyeballing them, alpha-keys the chosen one to RGBA, and renders pixel-level detail sheets | the pipeline needs an image to work from, or the artwork is not yet transparent and not yet judged for rigging suitability |
| `see-op-decompose` | one illustration → a layered, rig-ready PSD: the decomposition run, then the post-processing every decomposition needs — left/right splitting of bilateral layers (including shapes that touch, where connected components alone fails), repair of features the model renders too faint, a PNG per layer with an order manifest, and an alpha-halo audit | the artwork is a single flat image and must become a layered PSD, or a decomposition came out with merged halves or lost eyebrows |
| `rb2d-op-build-rig` | imports the layered PSD, runs AutoRig with role and side corrections so each layer lands on the right body part, then builds the named bone hierarchy (spine chain, face attachments, multi-bone hair strands, arm/leg chains, clothing chains) from a declarative spec stating every bone's world transform and parent explicitly | you have a layered PSD and need it rigged, or the artwork must not move when the rig is rebuilt |
| `rb2d-op-build-mesh-weights` | gives each slot a dense triangulated deform mesh bound to a chosen bone chain with distance-based skinning, so hair bends along its strand and a skirt swings from the waist; runs Rigby2D's own `generateMesh` and `autoWeights` so the result is ordinary editable rig data | the rig bends wrong, hair or cloth needs to deform rather than swing rigidly, or slots must be re-bound to their bones |
| **Animation** | | |
| `rb2d-op-animate-idle` | authors a seamless looping idle clip from a declarative motion spec — breathing on the spine, a lagging head tilt, phase-delayed secondary motion down hair and clothing, an arm sway, a timed eye blink — applies it atomically with `batch_edit`, and proves the loop closes | the rig needs to move, or an animation looks sideways, horizontal, or does not loop |
| **Export** | | |
| `rb2d-op-export-runtime` | publishes a rigged project — Spine 4.3 skeleton JSON with a packed atlas and page image, the binary `.skel`, a sprite sheet of an animation, and a rendered MP4 preview; covers both render engines and which works without the desktop app | the rig is finished and needs to reach a runtime — a game engine, a web player, or a review video |
| **The whole chain** | | |
| `2drig-op-run-pipeline` | runs the entire chain, or any slice of it, with the stage list as data (`references/pipeline.json`) so the sequence can be changed or resumed without touching code; every stage is one command from another skill in this set | you want the whole pipeline end to end, or one slice of it repeated with different settings |

---

## Where the boundaries are

- **`rb2d-op-*`** — Rigby2D procedures. These drive the Rigby2D editor and its MCP server.
- **`see-op-*`** — See-Through procedures. A different application with its own install and its own GPU stack.
- **`2drig-op-*`** — procedures for the *pipeline as a whole*, or for the artwork that feeds it. They span both applications, or neither.

The prefix says which application the skill belongs to. It keeps a Rigby2D procedure from
colliding with a See-Through one in a shared skills directory, and it tells an agent
immediately whether a skill needs Rigby2D installed at all.

---

## Rules for this catalog

1. **Every skill in `.skills/` has a row here, added in the same commit that created the
   file.** A skill that is not in the catalog **does not exist** — no agent will find it.
2. **A row says enough to decide whether to open the file.** If the row is longer than the
   skill behind it, the skill is unnecessary.
3. **The catalog is pruned with the skills, never after them.** A skill whose procedure no
   longer works — a command that changed, a path that moved — is worse than no skill,
   because an agent trusts it. When a prune finds a stale skill, **fix it or mark it**, and
   update this file in the same commit.
4. **A skill that lives elsewhere is still listed.** `spine-threejs-viewer` — the
   Three.js showcase built from an exported Spine runtime — stays with the project it
   serves, in `V:\04_Projects\2DRigging\workspace\.skills\`, because it is a deliverable
   of one job rather than a procedure for driving an application. It is reachable from the
   `viewer` and `viewer-test` stages of `2drig-op-run-pipeline` through the
   `projectSkills` variable.
