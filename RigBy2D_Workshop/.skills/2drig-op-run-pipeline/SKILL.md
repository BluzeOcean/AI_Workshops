---
name: 2drig-op-run-pipeline
description: Use when running the whole 2D rigging pipeline end to end — one illustration to a layered PSD, a bone rig, a looping idle, exported Spine runtimes and a browser viewer — or when running a slice of it. The stage list is data (pipeline.json), so the sequence can be changed or resumed without touching code, and every stage is one command from another skill in this set. Skip for a single stage: each stage has its own skill with its own detail.
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# 2drig-op-run-pipeline — the whole chain, as data

The pipeline is a list of stages in `references/pipeline.json`. The runner
executes them in order, stops at the first failure, and prints what each one
produced. Nothing about the sequence lives in code.

```bash
node scripts/run_pipeline.mjs --config references/pipeline.json
```

## Slices

```bash
node scripts/run_pipeline.mjs --config references/pipeline.json --from rig-ready --to mesh-weights
node scripts/run_pipeline.mjs --config references/pipeline.json --stage export-layers
node scripts/run_pipeline.mjs --config references/pipeline.json --dry-run
```

`--dry-run` prints every command without running it. That is the fastest way
to see what a stage will do before running it.

## Pointing it somewhere else

`--set name=value` overrides a var, so the same recipe runs into a scratch
directory without editing the config:

```bash
node scripts/run_pipeline.mjs --config references/pipeline.json \
    --from rig-ready --to viewer-test \
    --set psdDir=/tmp/run/psd \
    --set rigProject=/tmp/run/rig/anime_girl.rigby \
    --set exportsDir=/tmp/run/exports \
    --set viewerDir=/tmp/run/viewer
```

Vars may refer to other vars (`"rigby": "{toolsRoot}/Rigby2D"`), and
those are expanded before anything runs. The tools themselves live outside
the project, in `V:\06_App`.

Two vars are special:

- **`{skills}`** — this skill set's own directory.
- **`{py}`** — the interpreter that has numpy, Pillow, scipy and psd-tools on
  it. That is the See-Through environment's Python when it exists, and plain
  `python` otherwise. The setup stages use plain `python`, because they are
  what creates that environment.

## The stages

| Stage | Skill it comes from | What it produces |
|---|---|---|
| `setup-see-through` | see-op-setup | the repo, the venv, the checkpoints |
| `verify-see-through` | see-op-setup | proof the install imports and sees the GPU |
| `setup-rigby2d` | rb2d-op-install-editor | the repo, the release binary, the MCP registration |
| `mcp-handshake` | rb2d-op-install-editor | a live `initialize` + `tools/list` exchange |
| `source-qc` | 2drig-op-prepare-source | the candidates measured against the rigging gates |
| `source-key` | 2drig-op-prepare-source | the chosen candidate alpha-keyed to RGBA |
| `decompose` | see-op-decompose | the raw layered PSD |
| `rig-ready` | see-op-decompose | the rig-ready PSD: L/R splits, faint repair |
| `export-layers` | see-op-decompose | one PNG per layer + the order manifest |
| `audit-layers` | see-op-decompose | the contact sheet, composite and halo test |
| `import-rig` | rb2d-op-build-rig | the PSD in Rigby2D, with AutoRig's bones |
| `build-rig` | rb2d-op-build-rig | the target bone hierarchy |
| `rename-slots` | rb2d-op-build-rig | slot names without spaces |
| `mesh-weights` | rb2d-op-build-mesh-weights | dense deform meshes with smooth weights |
| `idle-make` | rb2d-op-animate-idle | the idle clip as a `batch_edit` operation list |
| `idle-apply` | rb2d-op-build-rig | the operation list applied to the project |
| `verify-loop` | rb2d-op-animate-idle | proof the loop closes |
| `export` | rb2d-op-export-runtime | Spine JSON, atlas, page, `.skel`, sprite sheet, MP4 |
| `viewer` | spine-threejs-viewer | the self-contained `index.html` |
| `viewer-test` | spine-threejs-viewer | a headless-browser check that it renders |

## Where the rig data lives

The recipe names the specs, and the specs are owned by the skills that use
them:

| What | Where |
|---|---|
| the 67-bone hierarchy | `rb2d-op-build-rig/references/example-spec.json` |
| the layer roles and sides | `rb2d-op-build-rig/references/example-roles.json` |
| the mesh bindings | `rb2d-op-build-mesh-weights/references/example-mesh-spec.json` |
| the idle motion | `rb2d-op-animate-idle/references/example-idle-spec.json` |

**The spec is the rig.** A new character needs new specs, not a new pipeline:
write the bone table for the character's proportions, map each layer to a
role, say which bones each layer's mesh follows, and describe the motion.
The stages themselves do not change.

## Order that matters

- **`rename-slots` before `mesh-weights`** — the mesh spec names slots by
  their renamed form (`back_hair`, not `back hair`).
- **`idle-apply` after `idle-make`** — the first writes an operation list,
  the second hands it to Rigby2D's `batch_edit`, which applies all of it in
  one transaction.
- **`decompose` before `rig-ready`** — the splits need the depth PSD and the
  sidecar JSON that the decomposition writes next to the PSD.

## Cost

`decompose` is the only expensive stage: it runs SDXL with LayerDiff 3D,
Marigold and SAM on the GPU, and takes minutes. Everything after it is
seconds. If the tools are already installed and a raw decomposition already
exists, start at `rig-ready`.
