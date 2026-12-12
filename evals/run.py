"""Run the plugin eval suite: python evals/run.py --max-cost-usd N [extra `claude plugin eval` options]

`claude plugin eval` only reads cases from inside the plugin directory, and the
repo keeps evals out of plugin/ so they never ship. This stages a temporary copy
(plugin/ + evals cases), runs the suite there and writes results to
evals/results/<timestamp>/ in the repo (git-ignored).
Cost: every case runs a real Claude session on your account (see the README).
"""
import shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ARGS = ["--scaffold", "--trust-plugin", "--no-publish"]
# Cases that run the builder need `--allow-tools Bash Edit Write`; claude plugin eval grants a shell
# only where it can sandbox it (Linux, macOS), so pass that grant yourself there.


def stage(dest):
    """Copy plugin/ to dest and the eval cases into dest/evals; return dest."""
    shutil.copytree(ROOT / "plugin", dest, ignore=shutil.ignore_patterns("__pycache__"))
    for case in sorted(p.parent for p in (ROOT / "evals").glob("*/prompt.md")):
        shutil.copytree(case, dest / "evals" / case.name)
    return dest


def command(staged, out, extra):
    return ["claude", "plugin", "eval", str(staged), "--output-dir", str(out), *DEFAULT_ARGS, *extra]


def has_cost_cap(args):
    """True if args set a spend cap: `--max-cost-usd N` or `--max-cost-usd=N`."""
    for i, a in enumerate(args):
        if a == "--max-cost-usd" and i + 1 < len(args) and args[i + 1] and not args[i + 1].startswith("-"):
            return True
        if a.startswith("--max-cost-usd=") and a.split("=", 1)[1]:
            return True
    return False


def main(argv=None):
    extra = sys.argv[1:] if argv is None else argv
    if not has_cost_cap(extra):
        print("refusing to run: every eval run costs real usage, so pass a spend cap, "
              "e.g. python evals/run.py --max-cost-usd 5", file=sys.stderr)
        return 2
    out = ROOT / "evals" / "results" / time.strftime("%Y%m%d-%H%M%S")
    with tempfile.TemporaryDirectory() as tmp:
        staged = stage(Path(tmp) / "artifact-studio")
        cmd = command(staged, out, extra)
        print(" ".join(cmd))
        return subprocess.call([shutil.which("claude") or "claude", *cmd[1:]])


if __name__ == "__main__":
    sys.exit(main())
