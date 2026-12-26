"""build.py's dry pass: every mistake of every file is reported together, nothing is built."""
import asyncio
import os
import shutil
import subprocess
import sys
import types
from pathlib import Path

import pytest

BUILD = Path(__file__).parent.parent / "skills" / "vibe-modelling-skill" / "scripts" / "build.py"

PIVOT = """ASSEMBLY: pivot v1 · ground block · units mm · file demo-pivot-v1
COMPONENTS:
  block = pivot-block v1
  pin = pivot-pin v1
MATES:
  pin.axis concentric block.Bore
  pin.head seating face of Body coincident block.bottom face of Base
PLACED:
  pin · at (0.000000, 0.000000, 0.000000) mm
FREE: pin turns about its axis
DRIVER: angle pin.front plane to block.front plane
EXPLODE:
  1. pin · down · 35
EXPECT: 2 components · 3 mates · no interference at DRIVER 0/90/180/270°
"""

needs_server = pytest.mark.skipif(not (shutil.which("solidworks-mcp") and shutil.which("uv")),
                                  reason="needs uv and the solidworks-mcp server (not SolidWorks)")


def build_module():
    pytest.importorskip("mcp")
    pytest.importorskip("jsonschema")
    sys.path.insert(0, str(BUILD.parent))
    import build
    return build


def test_interface_sizes_carry_their_expression(tmp_path):
    build = build_module()
    params = tmp_path / "params.py"
    params.write_text('INTERFACES = ["bore_d"]\nbore_d, wall = 32.0, 3\npiston_d = bore_d - 0.2\nouter = 20\n')
    p = build.load_params(params)
    assert p.piston_d == pytest.approx(31.8) and p.piston_d.expr == '("bore_d" - 0.2)'
    r = p.piston_d / 2
    assert r.expr == '(("bore_d" - 0.2) / 2)' and not isinstance(p.outer, build.Size) and not isinstance(p.wall, build.Size)
    assert (-(p.bore_d / 2)).expr == '(-("bore_d" / 2))' and (2 * p.bore_d).expr == '(2 * "bore_d")'
    assert build.plain([(r, 1.0)]) == [[15.9, 1.0]] and type(build.plain(r)) is float


def test_ties_follow_profile_points_and_mm_arguments():
    build = build_module()
    bore = build.Size(32.0, '"bore_d"')
    args = {"profile_mm": [[bore / 2, 0], [20, 0], [20, 30], [bore / 2, 30]], "depth_mm": bore}
    dims = {"x0": "x0@Croquis1", "x1": "x1@Croquis1", "y2": "y2@Croquis1", "depth": "D1@Cut"}
    values = {"x0@Croquis1": 16, "x1@Croquis1": 20, "y2@Croquis1": 30, "D1@Cut": 32}
    assert build.ties_of(args, dims, values) == {"x0@Croquis1": '("bore_d" / 2)', "D1@Cut": '"bore_d"'}
    with pytest.raises(RuntimeError, match="cannot drive"):
        build.ties_of(args, dims, {**values, "x0@Croquis1": 15})
    comps = [{"name": "cyl-1", "path": "C:/a/CYL.SLDPRT"}, {"name": "pin-1", "path": "C:/a/pin.SLDPRT"}]
    ties = {os.path.normcase("C:/a/cyl.SLDPRT"): {"x0@Croquis1": '("bore_d" / 2)'}}
    assert build.equations({"bore_d": 32.0}, ties, comps) == ['"bore_d" = 32.0', '"x0@Croquis1@cyl-1.Part" = ("bore_d" / 2)']


def test_export_and_drawing_run_after_the_save(tmp_path):
    build = build_module()
    calls = []

    class Server:
        async def call_tool(self, name, args):
            calls.append((name, args.get("path")))
            text = '{"ok": false, "error": "no template"}' if name == "make_drawing" else '{"ok": true}'
            return types.SimpleNamespace(content=[types.SimpleNamespace(text=text)], isError=False)

    steps = [("export", 1, {"path": "a.step"}), ("add_plane", 2, {}), ("make_drawing", 3, {"path": "a.pdf"})]
    report, saved = asyncio.run(build.build_part(Server(), tmp_path / "t-a-v1.py", steps, "shot.png", {}))
    assert [n for n, _ in calls] == ["new_part", "add_plane", "save_part", "screenshot", "close_part", "open_part", "export", "make_drawing", "close_part"]
    assert dict(calls)["export"] == str(tmp_path / "a.step")
    assert saved and len(report) == 1 and "make_drawing" in report[0] and "no template" in report[0]


TOOLS = {"set_material": {"type": "object", "required": ["name"], "properties": {
    "name": {"type": "string"}, "database": {"type": "string"}, "density_kg_m3": {"anyOf": [{"type": "number"}, {"type": "null"}]}}}}


def test_material_names_are_checked_before_the_build(tmp_path):
    build = build_module()
    known = {"aisi 1020": "AISI 1020", "aisi 1045 steel, cold drawn": "AISI 1045 Steel, cold drawn"}

    def errors(call):
        part = tmp_path / "t-a-v1.py"
        part.write_text(call + "\n")
        return build.load(part, TOOLS, known)[1]
    assert errors('set_material(name="aisi 1020")') == []
    assert errors('set_material("AISI 1021")') == ["line 1: SolidWorks has no material 'AISI 1021' · close names: AISI 1020"]
    assert errors('set_material(name="AISI 1021", database="my.sldmat")') == []
    assert errors('set_material(name="TPU", density_kg_m3=1210)') == []
    assert "'name' is a required property" in errors("set_material()")[0]


@needs_server
def test_the_servers_material_list_is_found():
    assert build_module().material_names()["6061 alloy"] == "6061 Alloy"


def test_a_file_of_the_same_name_open_from_another_folder_is_an_error(tmp_path):
    build = build_module()
    ours, other = tmp_path / "new" / "t-Pin-v1.SLDPRT", str(tmp_path / "old" / "T-pin-v1.SLDPRT")
    free = tmp_path / "new" / "t-lid-v1.SLDPRT"
    opened = {os.path.normcase(other): other}
    clashes = build.name_clashes([free, ours], opened)
    assert len(clashes) == 1 and other in clashes[0] and str(ours) in clashes[0]
    assert build.name_clashes([ours], {os.path.normcase(ours): str(ours)}) == []  # open from here: said when it is its turn


@needs_server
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


@needs_server
def test_assembly_spec_is_checked_with_the_parts(tmp_path):
    spec = tmp_path / "demo-pivot-v1.assembly.txt"
    text = PIVOT
    spec.write_text(text.replace("  pin · at (0.000000, 0.000000, 0.000000) mm\n", "").replace("concentric", "touches"), encoding="utf-8")
    part = tmp_path / "demo-pivot-pin-v1.py"
    part.write_text('add_plane(base="top", offset=1)\n')
    r = subprocess.run(["uv", "run", str(BUILD), str(part), str(spec)], capture_output=True, text=True, encoding="utf-8", timeout=300)
    assert r.returncode == 1
    assert "DRY demo-pivot-pin-v1.py line 1" in r.stdout
    assert "pin has no PLACED line" in r.stdout and "missing MOVES line" in r.stdout and "line 6: mate is not" in r.stdout
    assert "2 of 2 files have mistakes; nothing built" in r.stdout
