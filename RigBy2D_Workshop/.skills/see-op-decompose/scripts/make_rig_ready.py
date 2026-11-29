"""Turn a raw See-Through decomposition into a rig-ready layered PSD.

Runs the whole post-processing in one go:

  1. the built-in left/right split for the bilateral layers (See-Through's
     seg_wlr, with the numpy-scalar-safe JSON encoder);
  2. a connected-components split for the layers whose shapes are separate
     (the two eyes, the two irises);
  3. a gap-following cut for the layers whose shapes touch (the two boots);
  4. the rebuild that applies all the splits and repairs the faint layers.

Usage:
    python make_rig_ready.py --psd <raw.psd> --source <character.png>
                             --out <final.psd> [--work <dir>]
                             [--lr-tags handwear,legwear]
                             [--component-layers eyewhite,irides]
                             [--fused-layers footwear]
                             [--repair eyebrow]
                             [--rigby <rigby2d checkout>]

The fused layers are passed to seg_wlr as well as being cut by hand below, so
that the layer order matches the upstream pipeline (see the comment on step 1).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(cmd, cwd=None):
    print(f"$ {' '.join(str(c) for c in cmd)}", flush=True)
    subprocess.run([str(c) for c in cmd], cwd=cwd, check=True)


def psd_layer_names(path):
    from psd_tools import PSDImage
    return [l.name.strip() for l in PSDImage.open(path)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--psd", required=True)
    ap.add_argument("--source", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default=None)
    ap.add_argument("--lr-tags", default="")
    ap.add_argument("--component-layers", default="")
    ap.add_argument("--fused-layers", default="")
    ap.add_argument("--repair", default="eyebrow")
    ap.add_argument("--rigby", default=os.environ.get("RIGBY2D_HOME", ""))
    ap.add_argument("--see-through", default=None,
                    help="the See-Through checkout (default: $SEE_THROUGH_HOME, "
                         "else the repo this script's interpreter belongs to)")
    args = ap.parse_args()

    psd = Path(args.psd).resolve()
    source = Path(args.source).resolve()
    out = Path(args.out).resolve()
    work = Path(args.work).resolve() if args.work else out.parent / "layers_work"
    work.mkdir(parents=True, exist_ok=True)

    # Where the See-Through checkout is. The tools live outside the project,
    # so the ancestor walk is no longer enough: the flag and the environment
    # variable are the real sources, and the interpreter's own venv is the
    # last hint (this script runs with that interpreter's python).
    see_through = None
    if args.see_through:
        see_through = Path(args.see_through).resolve()
    elif os.environ.get("SEE_THROUGH_HOME"):
        see_through = Path(os.environ["SEE_THROUGH_HOME"]).resolve()
    else:
        exe = Path(sys.executable).resolve()
        # <repo>/.venv/Scripts/python.exe -> <repo>
        for parent in exe.parents:
            if (parent / "common" / "utils").is_dir():
                see_through = parent
                break

    csv = lambda s: [x.strip() for x in s.split(",") if x.strip()]
    lr_tags = csv(args.lr_tags)
    component_layers = csv(args.component_layers)
    fused_layers = csv(args.fused_layers)

    # ---- 1. the built-in left/right split --------------------------------
    # The fused layers are passed to seg_wlr as well, even though their actual
    # cut is done below. seg_wlr pops every tag it is given and re-appends it
    # at the end of the part list, and the list is then sorted by depth with a
    # stable sort. Marigold gives the stockings and the boots the *same*
    # pseudo-depth (0.8666666746139526), so their relative draw order is
    # decided purely by that re-append. Passing the fused tags keeps the
    # order stable against the upstream pipeline.
    stem = psd.stem
    current = psd
    seg_tags = list(lr_tags)
    for layer in fused_layers:
        if layer not in seg_tags:
            seg_tags.append(layer)
    if seg_tags:
        work_psd = work / f"{stem}.psd"
        shutil.copy(psd, work_psd)
        # The split reads a sidecar JSON and a matching depth PSD. Their names
        # follow the PSD's stem, but the sidecar may still carry the name the
        # PSD had before it was renamed, so try a few candidates.
        for candidates in ([f"{stem}.psd.json", f"{psd.name}.json"],
                           [f"{stem}_depth.psd", f"{stem}.psd_depth.psd"]):
            for name in candidates:
                src = psd.parent / name
                if src.exists():
                    shutil.copy(src, work_psd.parent / name)
                    break
            else:
                raise SystemExit(
                    f"no sidecar or depth file found next to {psd} (looked for {candidates})")
        lr_cmd = [sys.executable, HERE / "run_lr_split.py", work_psd, ",".join(seg_tags)]
        if see_through:
            lr_cmd += ["--see-through", str(see_through)]
        run(lr_cmd)
        current = work_psd.parent / f"{stem}_lrsplit.psd"
        if not current.exists():
            raise SystemExit(f"the left/right split did not produce {current}")

    # ---- 2 and 3. the extra splits ---------------------------------------
    layer_names = psd_layer_names(current)
    splits = []
    for layer in component_layers:
        d = work / f"split_{layer}"
        run([sys.executable, HERE / "split_components.py", current, layer, d])
        splits.append({"layer": layer, "dir": str(d)})
    for layer in fused_layers:
        if layer not in layer_names:
            # seg_wlr already managed to split it - nothing left to do.
            print(f"'{layer}' was already split by seg_wlr, skipping the manual cut")
            continue
        d = work / f"split_{layer}"
        run([sys.executable, HERE / "split_fused_layer.py", current, layer, d])
        splits.append({"layer": layer, "dir": str(d)})

    # ---- 4. rebuild --------------------------------------------------------
    splits_json = work / "splits.json"
    splits_json.write_text(json.dumps(splits, indent=1), encoding="utf-8")

    node = "node"
    rebuild = HERE / "rebuild_psd.mjs"
    cmd = [node, rebuild, current, source, splits_json, out, "--repair", args.repair]
    if args.rigby:
        cmd += ["--rigby", args.rigby]
    run(cmd)

    print(f"\nrig-ready PSD: {out}")


if __name__ == "__main__":
    main()
