"""Run See-Through's left/right part split with a numpy-scalar-safe JSON encoder.

Upstream's NumpyEncoder covers a fixed list of numpy int/float types and raises
on np.intc (what OpenCV's connectedComponentsWithStats returns), so the sidecar
JSON write fails after the PSD itself has been written. This patches the
encoder to handle any numpy scalar and re-runs the split.

Must run with the See-Through environment's Python (it needs OpenCV and the
repo's own utils).

Usage:
    python run_lr_split.py <psd> <tags,comma,separated> [--see-through <repo>]
"""
import json
import os
import os.path as osp
import sys
from pathlib import Path

import numpy as np


def find_repo(explicit=None):
    """The See-Through checkout: an explicit path, or the nearest ancestor
    directory containing tools/see-through."""
    if explicit:
        return Path(explicit).resolve()
    env = os.environ.get("SEE_THROUGH_HOME")
    if env:
        return Path(env).resolve()
    here = Path(__file__).resolve().parent
    for d in [here, *here.parents]:
        candidate = d / "tools" / "see-through"
        if (candidate / "common" / "utils").is_dir():
            return candidate
    raise SystemExit(
        "no See-Through checkout found: pass --see-through <path> or set SEE_THROUGH_HOME")


def main():
    argv = sys.argv[1:]
    explicit = None
    if "--see-through" in argv:
        i = argv.index("--see-through")
        explicit = argv[i + 1]
        del argv[i:i + 2]
    srcp, tags = argv[0], argv[1].split(",")

    repo = find_repo(explicit)
    sys.path.insert(0, str(repo / "common"))

    try:
        from utils import io_utils
        from utils.inference_utils import seg_wlr_psd
    except ImportError as e:
        raise SystemExit(
            f"could not import See-Through's utils from {repo / 'common'}: {e}\n"
            "Run this with the See-Through environment's Python.")

    orig = io_utils.NumpyEncoder.default

    def default(self, obj):
        if isinstance(obj, np.generic):
            item = obj.item()
            if isinstance(item, (bool, np.bool_)):
                return bool(item)
            if isinstance(item, (int, np.integer)):
                return int(item)
            if isinstance(item, (float, np.floating)):
                return float(item)
            return item
        return orig(self, obj)

    io_utils.NumpyEncoder.default = default

    seg_wlr_psd(srcp, tags)

    out = osp.splitext(srcp)[0] + "_lrsplit.psd"
    side = out + ".json"
    print("psd  ->", out)
    print("json ->", side, os.path.getsize(side) if osp.exists(side) else "MISSING")
    with open(side, encoding="utf-8") as f:
        data = json.load(f)
    print("parts:", sorted(data["parts"].keys()))


if __name__ == "__main__":
    main()
