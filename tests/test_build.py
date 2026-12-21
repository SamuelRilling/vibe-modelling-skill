"""build.py's dry pass: every mistake of every file is reported together, nothing is built."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

BUILD = Path(__file__).parent.parent / "skills" / "vibe-modelling-skill" / "scripts" / "build.py"

pytestmark = pytest.mark.skipif(not (shutil.which("solidworks-mcp") and shutil.which("uv")),
                                reason="needs uv and the solidworks-mcp server (not SolidWorks)")


def test_two_planted_mistakes_both_reported(tmp_path):
    a = tmp_path / "t-a-v1.py"
    b = tmp_path / "t-b-v1.py"
    a.write_text('L = 10\nadd_plane(base="top", offset=L)\nexpect(bodies=1)\n')
    b.write_text('add_plane(base="top")\nadd_chamferr(distance_mm=1)\nadd_hole_on_face(diameter_mm=5)\n')
    r = subprocess.run(["uv", "run", str(BUILD), str(a), str(b)], capture_output=True, text=True, encoding="utf-8", timeout=300)
    assert r.returncode == 1
    out = r.stdout
    assert "DRY t-a-v1.py line 2" in out and "offset" in out and "add_plane(base" in out
    assert "DRY t-b-v1.py line 2" in out and "add_chamfer(distance_mm" in out
    assert "DRY t-b-v1.py line 3" in out and "face" in out
    assert "nothing built" in out
    assert not list(tmp_path.glob("*.SLDPRT"))
