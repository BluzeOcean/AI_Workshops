"""Install See-Through: the repo, an isolated CPython 3.12 environment with the
PyTorch CUDA build that matches the GPU, the pinned requirements, the assets
junction, and the three pretrained checkpoints.

Idempotent: each step is skipped when it is already done.

Usage:
    python setup_see_through.py --workspace <workspace>
                                [--torch-index <url>] [--python 3.12] [--no-weights]
"""
import argparse
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

REPO_URL = "https://github.com/shitagaki-lab/see-through.git"
BRANCH = "main"
TORCH_SPEC = ["torch==2.8.0+cu128", "torchvision==0.23.0+cu128", "torchaudio==2.8.0+cu128"]
DEFAULT_TORCH_INDEX = "https://download.pytorch.org/whl/cu128"
MODELS = [
    "layerdifforg/seethroughv0.0.2_layerdiff3d",
    "24yearsold/seethroughv0.0.1_marigold",
    "24yearsold/l2d_sam_iter2",
]


def run(cmd, cwd=None, env=None):
    print(f"$ {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def is_reparse_point(path):
    """True for a Windows symlink or junction.

    `os.path.islink` only reports file symlinks on Windows -- a directory
    junction looks like a plain (dead) directory to it. `os.path.lexists`
    is true for the entry itself; `os.path.exists` follows it.
    """
    try:
        st = os.lstat(path)
    except OSError:
        return False
    return bool(getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def sh(cmd, cwd=None):
    print(f"$ {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=cwd, check=True, shell=isinstance(cmd, str))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--repo", default=None,
                    help="where the checkout lives (default: $SEE_THROUGH_HOME, "
                         "else <workspace>/tools/see-through)")
    ap.add_argument("--python", default="3.12", help="interpreter version for the venv")
    ap.add_argument("--torch-index", default=DEFAULT_TORCH_INDEX)
    ap.add_argument("--no-weights", action="store_true")
    args = ap.parse_args()

    workspace = Path(args.workspace).resolve()
    if args.repo:
        repo = Path(args.repo).resolve()
    elif os.environ.get("SEE_THROUGH_HOME"):
        repo = Path(os.environ["SEE_THROUGH_HOME"]).resolve()
    else:
        repo = workspace / "tools" / "see-through"
    venv = repo / ".venv"

    # ---- 1. the repository ------------------------------------------------
    print("\n=== [1] clone or update the repository ===")
    if (repo / ".git").exists():
        sh("git fetch --depth 1 origin " + BRANCH, cwd=repo)
        sh("git checkout " + BRANCH, cwd=repo)
        sh("git pull --ff-only", cwd=repo)
    else:
        repo.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--depth", "1", "--branch", BRANCH, REPO_URL, str(repo)])

    # ---- 2. the virtual environment --------------------------------------
    print("\n=== [2] the virtual environment (CPython %s) ===" % args.python)
    if not (venv / "Scripts" / "python.exe").exists() and not (venv / "bin" / "python").exists():
        if shutil.which("uv"):
            run(["uv", "venv", "--python", args.python, str(venv)])
        else:
            run([sys.executable, "-m", "venv", str(venv)])
    else:
        print("venv already exists")

    py = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    run([str(py), "--version"])

    pip = ["pip", "install"]
    if shutil.which("uv"):
        pip = ["uv", "pip", "install", "--python", str(py)]
    else:
        pip = [str(py), "-m", "pip", "install"]

    # ---- 3. the packages --------------------------------------------------
    print("\n=== [3] PyTorch (CUDA) and the pinned requirements ===")
    probe = subprocess.run([str(py), "-c", "import torch;print(torch.__version__)"],
                           capture_output=True, text=True)
    if probe.returncode == 0 and "+cu" in probe.stdout:
        print(f"torch {probe.stdout.strip()} already installed")
    else:
        run(pip + TORCH_SPEC + ["--index-url", args.torch_index])

    req = repo / "requirements.txt"
    if req.exists():
        run(pip + ["-r", str(req)], cwd=repo)

    # ---- 4. the assets directory ------------------------------------------
    # Upstream ships these files as `common/assets` and expects a root-level
    # `assets` pointing at them -- normally a symlink. We make it a real
    # directory instead: a link stops resolving when the checkout is moved or
    # copied to another machine, which is exactly what this install does. The
    # contents are small, and `/assets` is gitignored upstream, so a copy never
    # shows up in `git status`.
    print("\n=== [4] the assets directory ===")
    src_assets = repo / "common" / "assets"
    assets = repo / "assets"
    if not src_assets.is_dir():
        print(f"!! {src_assets} is missing - skipping")
    elif os.path.lexists(assets) and is_reparse_point(assets):
        # a symlink or a junction: remove the entry itself, never its target
        print("assets is a link - replacing it with a real directory")
        try:
            os.rmdir(assets)
        except OSError:
            os.unlink(assets)
    written = 0
    if not assets.exists():
        shutil.copytree(src_assets, assets)
        written = sum(1 for f in assets.rglob("*") if f.is_file())
    else:
        # refresh whatever is missing or older than its source, so a git pull
        # that changes an asset does not leave a stale copy behind
        for f in src_assets.rglob("*"):
            if not f.is_file():
                continue
            dst = assets / f.relative_to(src_assets)
            if not dst.exists() or dst.stat().st_mtime < f.stat().st_mtime:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dst)
                written += 1
    print(f"assets ready ({written} file(s) written)")

    # ---- 5. the checkpoints ----------------------------------------------
    if not args.no_weights:
        print("\n=== [5] the pretrained checkpoints ===")
        models = repo / "models"
        models.mkdir(exist_ok=True)
        env = dict(os.environ, HF_HUB_DISABLE_XET="1", HF_HUB_DISABLE_IMPLICIT_TOKEN="1")
        code = (
            "from huggingface_hub import snapshot_download;import os,sys\n"
            "repo=sys.argv[1]\n"
            "p=snapshot_download(repo_id=repo, local_dir=os.path.join(sys.argv[2], repo.split('/')[-1]),"
            " token=False, max_workers=2)\n"
            "print('OK', repo, '->', p)\n"
        )
        for repo_id in MODELS:
            run([str(py), "-c", code, repo_id, str(models)], env=env)

    print("\nSee-Through is ready. Verify with: python verify_see_through.py --workspace %s" % workspace)


if __name__ == "__main__":
    main()
