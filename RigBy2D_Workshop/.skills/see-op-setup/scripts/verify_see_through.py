"""Verify a See-Through installation: the packages import, the GPU is visible,
the repo's own utils load, and each checkpoint is present.

Usage:
    python verify_see_through.py --workspace <workspace> [--json]
"""
import argparse
import json
import os
import sys
from pathlib import Path

MODELS = {
    "layerdiff3d": "layerdifforg/seethroughv0.0.2_layerdiff3d",
    "marigold": "24yearsold/seethroughv0.0.1_marigold",
    "sam_body_parsing": "24yearsold/l2d_sam_iter2",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--repo", default=None,
                    help="where the checkout lives (default: $SEE_THROUGH_HOME, "
                         "else <workspace>/tools/see-through)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.repo:
        repo = Path(args.repo).resolve()
    elif os.environ.get("SEE_THROUGH_HOME"):
        repo = Path(os.environ["SEE_THROUGH_HOME"]).resolve()
    else:
        repo = Path(args.workspace).resolve() / "tools" / "see-through"
    report = {"repo": str(repo), "ok": True}

    # -- packages ---------------------------------------------------------
    try:
        import torch
        report["torch"] = torch.__version__
        report["cuda_available"] = torch.cuda.is_available()
        report["cuda_device"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
        if not torch.cuda.is_available():
            report["ok"] = False
            report["error"] = "torch cannot see a CUDA device"
    except Exception as e:
        report["ok"] = False
        report["error"] = f"torch import failed: {e}"
        print(json.dumps(report, indent=2))
        return 1

    # -- the repo's own modules -------------------------------------------
    for mod, rel in (("diffusers", None), ("transformers", None),
                     ("psd_tools", None), ("cv2", None), ("utils.inference_utils", "common")):
        try:
            if rel:
                sys.path.insert(0, str(repo / rel))
            __import__(mod)
            report[mod] = "ok"
        except Exception as e:
            report[mod] = f"FAILED: {e}"
            report["ok"] = False

    # -- the checkpoints ---------------------------------------------------
    models_dir = repo / "models"
    report["models"] = {}
    for key, repo_id in MODELS.items():
        d = models_dir / repo_id.split("/")[-1]
        present = d.exists() and any(d.rglob("*.safetensors")) or any(d.rglob("*.bin")) if d.exists() else False
        size = sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) if d.exists() else 0
        report["models"][key] = {"dir": str(d), "present": bool(present), "bytes": size}
        if not present:
            report["ok"] = False

    # -- the assets junction ----------------------------------------------
    report["assets"] = (repo / "assets").exists()

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for k, v in report.items():
            print(f"{k}: {v}")
        print("\nOK" if report["ok"] else "\nNOT READY")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
