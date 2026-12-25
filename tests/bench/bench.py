# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Build the bench models from their text files through the real build.py, with their GIFs, in SolidWorks.

    uv run tests/bench/bench.py [--stills <folder>] [radial] [hinge] [slider] [stack]

SolidWorks must be running. Each model is copied to a fresh temporary folder, its make_assembly.py writes the spec,
build.py does the rest. One PASS or FAIL line per model with its times; a WARNING in the report is a FAIL. Exit code 1 on
any FAIL, and the folder of a failed model stays. --stills copies every stills sheet there. All four take about 15 minutes.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[1] / "skills" / "vibe-modelling-skill"
BUILD = SKILL / "scripts" / "build.py"
MODELS = {"radial": HERE / "radial", "hinge": SKILL / "example", "slider": HERE / "slider", "stack": HERE / "stack"}
BAD = ("FAIL", "WARNING", "KEPT", "NOTE", "DRY", "Traceback")


def run(files):
    """build.py on these files: (exit code, [(seconds since the start, line)])."""
    started, lines = time.time(), []
    process = subprocess.Popen(["uv", "run", str(BUILD), *map(str, files)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding="utf-8", env={**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"})
    for line in process.stdout:
        lines.append((time.time() - started, line.rstrip()))
    return process.wait(), lines


def prepare(name, folder):
    """The model's files in folder: (part files, spec)."""
    shutil.copytree(MODELS[name], folder, ignore=shutil.ignore_patterns("__pycache__", "bought"))
    shutil.copy(SKILL / "solidworks.md", folder)  # the stack reads its material names there
    bought = MODELS[name] / "bought"
    if bought.exists():  # made apart: to the assembly it is only a SLDPRT in the folder
        made = folder.parent / "bought"
        shutil.copytree(bought, made)
        code, lines = run(made.glob("*.py"))
        if code:
            raise RuntimeError("\n".join(line for _, line in lines))
        for model in made.glob("*.SLDPRT"):
            shutil.copy(model, folder)
    subprocess.run([sys.executable, str(folder / "make_assembly.py")], check=True, cwd=folder, stdout=subprocess.DEVNULL)
    return sorted(folder.glob("*-v*.py")), next(folder.glob("*.assembly.txt"))


def bench(name, stills):
    """Build one model and print its line; return whether it passed."""
    root = Path(tempfile.mkdtemp(prefix=f"bench-{name}-"))
    folder = root / name
    try:
        parts, spec = prepare(name, folder)
        code, lines = run([*parts, spec])
    except Exception as error:
        print(f"FAIL {name}: {error}\n  {root}", flush=True)
        return False
    sheet = next(folder.glob("*-stills.png"), None)
    bad = [line for _, line in lines if line.strip().startswith(BAD)]
    if code or bad or sheet is None or not list(folder.glob("*.gif")):
        print(f"FAIL {name} (exit code {code}{', no GIF' if sheet is None else ''})")
        print("\n".join("  " + line for _, line in lines) + f"\n  {folder}", flush=True)
        return False
    built = max(t for t, line in lines if line.startswith("PASS") and line.endswith(".py"))
    stood = next(t for t, line in lines if line == f"PASS {spec.name}")
    print(f"PASS {name}: {len(parts)} parts {built:.0f} s, assembly {stood - built:.0f} s, GIF {lines[-1][0] - stood:.0f} s", flush=True)
    if stills:
        stills.mkdir(parents=True, exist_ok=True)
        shutil.copy(sheet, stills / f"{name}.png")
    shutil.rmtree(root, ignore_errors=True)
    return True


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("models", nargs="*", metavar="model", help=", ".join(MODELS))
    parser.add_argument("--stills", type=Path)
    args = parser.parse_args()
    unknown = set(args.models) - set(MODELS)
    if unknown:
        parser.error(f"no model {', '.join(sorted(unknown))}; there are {', '.join(MODELS)}")
    results = [bench(name, args.stills) for name in args.models or MODELS]
    sys.exit(not all(results))
