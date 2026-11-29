# See-Through install and control surface

**Status:** active
**Recorded:** 2026-11-17

## The install

| | |
|---|---|
| Where | `V:\06_App\See-Through` — **not** inside any project |
| Source | `https://github.com/shitagaki-lab/see-through.git`, branch `main`, HEAD `fc4440d` |
| Python env | `.venv/` — CPython 3.12.13, torch 2.8.0+cu128 (CUDA 12.8) |
| Weights | `models/` — the three pre-fetched checkpoints (LayerDiff3D, Marigold depth, SAM body parsing) |

The system Python is 3.13 and the pinned requirements do not fit it. **Always use
`.venv/Scripts/python.exe`** — the system interpreter is the wrong one and the
failure looks like a dependency error rather than a version error.

## How to talk to it

There is no MCP server and no CLI wrapper. It is a **Python library plus one
entry script**:

```
.venv/Scripts/python.exe inference/scripts/inference_psd.py \
  --srcp <image.png> --save_to_psd --save_dir <out> \
  --repo_id_layerdiff models/seethroughv0.0.2_layerdiff3d \
  --repo_id_depth     models/seethroughv0.0.1_marigold --seed 42
```

The repo-relative `models/` paths are why the script must be run **from inside the
checkout** — `cwd` is part of the contract.

The real work happens after decomposition, in the scripts under
`.skills/see-op-decompose/scripts/`: left/right splitting, faint-feature repair,
layer export and the alpha-halo audit. See that skill.

## Resolving the version

Resolve `SEE_THROUGH_HOME` (or an explicit `--see-through`), then read the commit
the checkout is on. Do not pin a commit in a skill — the branch is `main` and moves.
