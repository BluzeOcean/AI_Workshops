---
name: see-op-setup
description: Use when installing, re-installing or repairing the open-source See-Through single-image layer decomposition tool (shitagaki-lab/see-through) — clones the repo, builds an isolated CPython 3.12 environment with the PyTorch CUDA build that matches the local GPU, installs the pinned requirements, creates the assets directory the scripts expect, pre-fetches the three pretrained checkpoints from HuggingFace, and verifies the whole stack imports and sees the GPU. Skip for the decomposition run itself (see see-op-decompose), for other layer-separation tools, or when See-Through is already installed and its weights are present.
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# see-op-setup — install See-Through and its weights

See-Through turns one flat anime illustration into up to 23 depth-ordered,
occlusion-inpainted semantic layers and writes them as a layered PSD. It is
diffusion-based, so the environment has to be right before anything runs.

## What gets installed

```
V:/06_App/See-Through/          the repo (default branch: main)
V:/06_App/See-Through/.venv/    CPython 3.12 + torch (cu128) + pinned requirements
V:/06_App/See-Through/models/   the three checkpoints, pre-fetched
```

The tools live outside the project, in `V:\06_App`. The location comes from
`--repo`, else `$SEE_THROUGH_HOME`, else the `toolsRoot` var in the pipeline
recipe (`V:/06_App`), else — only for a checkout that has not been
restructured yet — the nearest ancestor directory containing `tools/see-through`.

## Steps

```bash
python scripts/setup_see_through.py --workspace <workspace> [--repo V:/06_App/See-Through]
```

Idempotent: it skips the clone, the venv and the pip installs when they are
already there, and only fetches checkpoints that are missing.

Verify at any time:

```bash
python scripts/verify_see_through.py --workspace <workspace> [--repo V:/06_App/See-Through]
```

It imports `torch`, the diffusers pipeline and the repo's own utils, prints
the CUDA device, and checks each checkpoint directory.

## The version constraint that matters

**The requirements are pinned for CPython 3.12.** The system Python may be
3.13, and `numpy==2.2.6`, `transformers==5.0.0` and the pinned Qt stack do
not resolve there. Create the environment explicitly on 3.12:

```bash
uv venv --python 3.12 .venv
```

`uv` is the quickest way — it will use a managed 3.12 if one is present and
download one if not. `uv pip install` is also much faster than `pip`.

## The three checkpoints

| Model | Repo | What it does |
| --- | --- | --- |
| LayerDiff 3D | `layerdifforg/seethroughv0.0.2_layerdiff3d` | transparent layer generation (SDXL) |
| Marigold depth | `24yearsold/seethroughv0.0.1_marigold` | pseudo-depth for the anime character |
| SAM body parsing | `24yearsold/l2d_sam_iter2` | semantic body-part segmentation |

They download on first use, but pre-fetching makes the run reproducible and
surfaces network problems early.

## HuggingFace environment quirks

On some Windows machines the download fails twice over:

- `HF_TOKEN_PATH` is set to a path **with literal quote characters**, which
  `huggingface_hub` then tries to read verbatim and fails on.
- The **xet** transfer backend raises `OSError: [Errno 123]` on Windows paths.

The work-around used here:

```bash
HF_HUB_DISABLE_XET=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1   # plus token=False in snapshot_download
```

These repos are public, so no token is needed. If an authenticated fetch is
required, set `HF_TOKEN_PATH` to the **unquoted** path of the token file.

## The `assets` directory

The scripts expect an `assets` directory at the repo root. Upstream keeps the
files in `common/assets` and expects a link there; **we make it a real
directory instead**, because a link stops resolving when the checkout is
moved or copied to another machine, and this install moves.

`setup_see_through.py` does it — it copies `common/assets` to `assets/`, and
refreshes any file that is missing or older than its source, so a `git pull`
that changes an asset does not leave a stale copy behind. Upstream gitignores
`/assets`, so the copy never shows up in `git status`.

To do it by hand:

```bash
cd <see-through checkout>
python -c "import shutil; shutil.copytree('common/assets','assets',dirs_exist_ok=True)"
```

Check the result with `ls assets/arial.ttf` — that font is loaded by the
visualisation code at runtime.

## Gotchas

- **Always run the scripts from the repo root** — they resolve `common/` and
  `annotators/` relative to the working directory.
- The default `--resolution` is 1280 for the layer model and 768 for the
  depth model (the depth model was trained at 768).
- The bf16 pipeline wants 12–16 GB of VRAM at 1280. Below that use
  `--group_offload` (about 10 GB) or the quantized variant.
- The venv is large: about 8 GB of packages (mostly torch) plus about 14 GB
  of checkpoints.
