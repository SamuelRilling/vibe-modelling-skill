"""Reading and matching mates: no SolidWorks. The faces here are the ones assembly.py would read."""
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "vibe-modelling-skill" / "scripts"))
import mates  # noqa: E402
import saved  # noqa: E402

SPEC = """ASSEMBLY: crank v1 · ground case · units mm · file toy-crank-v1
COMPONENTS:
  case = case v1
  crank = crank v1
  slide = slide v1
MATES:
  crank.Shaft axis concentric case.Bore axis
  crank.Web back face distance 1.5 case.Wall front face
  slide.Body axis concentric case.Spigot #3 axis · crown outward
  slide.top plane parallel crank.front plane
PLACED:
  crank · at (0, −5.5, 12) mm · rotated (90, 0, -90)°
  slide · at (1, 2, 3) mm
MOVES: crank, slide
DRIVER: angle crank.front plane to case.right plane · 0° = up · positive = counter-clockwise seen from the front
EXPECT: 3 components · 5 mates · no interference at DRIVER 0/45/-30° · slide origin at (0, 72, 0) / (0, 58.788, −1) / (0, 48, 0)
"""


def errors(old, new):
    assert old in SPEC
    return " | ".join(mates.read(SPEC.replace(old, new))[1])


def test_poses_mates_driver_and_expect_are_read():
    plan, problems = mates.read(SPEC)
    assert problems == []
    assert plan.assembly.placed["crank"] == (0, -5.5, 12, 90, 0, -90)
    assert plan.assembly.placed["slide"] == (1, 2, 3, 0, 0, 0)
    assert [m.relation for m in plan.mates] == ["concentric", "distance", "concentric", "parallel"]
    assert plan.mates[1].distance == 1.5 and plan.mates[1].a.text == "Web back face"
    assert plan.mates[2].b == mates.Ref("case", "Spigot #3 axis", "axis", "Spigot #3")
    assert plan.mates[3].a == mates.Ref("slide", "top plane", "plane", "top")
    assert plan.sense == (0, 0, 1)
    assert plan.angles == (0, 45, -30)
    points, tolerance = plan.origins["slide"]
    assert points[1] == (0, 58.788, -1) and tolerance == 0.01


def test_sense_and_tolerance_follow_the_spec():
    assert mates.read(SPEC.replace("counter-clockwise seen from the front", "clockwise seen from front (+Z)"))[0].sense == (0, 0, -1)
    assert mates.read(SPEC.replace("counter-clockwise seen from the front", "whatever"))[0].sense is None
    assert mates.read(SPEC.replace("58.788", "58.8"))[0].origins["slide"][1] == pytest.approx(0.05)


def test_static_assembly_is_checked_as_placed():
    text = SPEC[:SPEC.index("DRIVER:")] + "DRIVER: none\nEXPECT: 3 components · 4 mates · no interference as placed · slide origin at (1, 2, 3)\n"
    plan, problems = mates.read(text)
    assert problems == [] and plan.driver is None and plan.angles == (0,)


def test_mistakes_are_reported():
    assert "mate is not" in errors("concentric case.Bore axis", "touches case.Bore axis")
    assert "5 mates, the spec lists 4" in errors("  slide.top plane parallel crank.front plane\n", "")
    assert "2 readable positions for 3 angles" in errors(" / (0, 48, 0)", "")
    assert "gives no DRIVER angles" in errors(" at DRIVER 0/45/-30°", "")
    assert "ghost is not in COMPONENTS" in errors("slide.top plane", "ghost.top plane")
    assert "DRIVER is not" in errors("crank.front plane to", "crank.Shaft axis to")
    assert "not an axis" in errors("Web back face", "Web")


def test_moves_lists_what_is_inserted_free():
    assert mates.read(SPEC)[0].moves == ("crank", "slide")
    assert mates.read(SPEC.replace("MOVES: crank, slide", "MOVES: slide,\n  crank"))[0].moves == ("crank", "slide")


def test_moves_mistakes_are_reported():
    assert "missing MOVES line" in errors("MOVES: crank, slide\n", "")
    assert "missing MOVES line" in errors("MOVES: crank, slide", "FREE: the crank turns")
    assert "MOVES: crnak is not in COMPONENTS" in errors("MOVES: crank", "MOVES: crnak")
    assert "both fixed" not in errors("MOVES: crank", "MOVES: crnak")  # the typo is the one mistake
    assert "an empty name is not in COMPONENTS" in errors("MOVES: crank, slide", "MOVES:")
    assert "case is the ground part" in errors("MOVES: crank", "MOVES: case, crank")
    lid = SPEC.replace("  slide = slide v1\n", "  slide = slide v1\n  lid = lid v1\n").replace("3 components", "4 components")
    assert mates.read(lid)[1] == []  # not listed: fixed, without mates
    assert "MOVES: lid has no line under MATES" in " ".join(mates.read(lid.replace("MOVES: crank", "MOVES: lid, crank"))[1])


def test_a_mate_between_two_fixed_parts_is_reported():
    # slide is not listed, so its mate to the case holds two fixed parts; the one to the moving crank is right
    problems = mates.read(SPEC.replace("MOVES: crank, slide", "MOVES: crank"))[1]
    assert len(problems) == 1 and problems[0].startswith("line 9:") and "slide and case are both fixed" in problems[0]
    # the DRIVER is a mate too
    assert "DRIVER angle crank.front plane to case.right plane: crank and case are both fixed" in errors("MOVES: crank, slide", "MOVES: slide")


def test_a_static_assembly_has_no_mates_and_moves_none():
    mated = SPEC[:SPEC.index("MOVES:")] + "MOVES: none\nDRIVER: none\nEXPECT: 3 components · 4 mates · no interference as placed\n"
    assert sum("are both fixed" in e for e in mates.read(mated)[1]) == 4
    bare = mated[:mated.index("  crank.Shaft axis")] + mated[mated.index("PLACED:"):].replace("4 mates", "0 mates")
    plan, problems = mates.read(bare)
    assert problems == [] and plan.moves == () and plan.mates == ()


def test_a_driver_needs_something_that_moves():
    assert "nothing can turn with MOVES: none" in errors("MOVES: crank, slide", "MOVES: none")


def test_plane_mates_are_made_before_axis_mates():
    # proof run 2: the master rod mated concentric first turned over off its pose
    plan = mates.read(SPEC)[0]
    assert [plan.mates[k].relation for k in mates.mate_order(plan.mates)] == ["distance", "parallel", "concentric", "concentric"]


# --- Matching ---

HOME = mates.pose(0, 0, 0, 0, 0, 0)


def cylinder(x, y, feature, radius=5.0, half=10.0):
    return mates.Surface("axis", (x, y, 0), (0, 0, 1), half, (feature,), radius)


def flat(z, up, *features):
    return mates.Surface("plane", (0, 0, z), (0, 0, up), 20.0, features)


def ref(instance, text, relation="concentric"):
    return mates.read_ref(instance, text, relation)


def pick(relation, a, faces_a, b, faces_b, pose_a=HOME, pose_b=HOME, distance=0.0, aligned=None):
    mate = mates.Mate("m", relation, ref("a", a, relation), ref("b", b, relation), distance, aligned)
    sides = [[mates.placed(s, at) for s in mates.candidates(r, faces, 30.0)]
             for r, faces, at in ((mate.a, faces_a, pose_a), (mate.b, faces_b, pose_b))]
    return mates.pick(mate, *sides)


PIN = [cylinder(0, 0, "Pin body", 2.5)]
ROD = [cylinder(0, 0, "Big eye"), cylinder(40, 0, "Small eye"), cylinder(0, 0, "Body", 8)]


def test_pose_turns_x_then_y_then_z():
    rotation, _ = mates.pose(0, 0, 0, 90, 0, 90)  # the radial crank: axis +Y to +Z, throw +X to +Y
    assert mates.turned(rotation, (0, 1, 0)) == pytest.approx((0, 0, 1))
    assert mates.turned(rotation, (1, 0, 0)) == pytest.approx((0, 1, 0))
    assert mates.turned(mates.pose(0, 0, 0, 90, 90, 0)[0], (0, 1, 0)) == pytest.approx((1, 0, 0))


def test_turn_axis_follows_the_right_hand_rule():
    before, after = mates.pose(0, 0, 0, 90, 0, 90)[0], mates.pose(0, 0, 0, 90, 0, 120)[0]
    assert mates.turn_axis(before, after) == pytest.approx((0, 0, 0.5))


def test_axis_is_the_coaxial_pair_whatever_its_name():
    _, b, note = pick("concentric", "Pin axis", PIN, "Wrist bore axis", ROD, pose_a=mates.pose(40, 0, 0, 0, 0, 0))
    assert b.features == ("Small eye",) and note == ""


def test_a_name_on_another_axis_is_noted():
    note = pick("concentric", "Pin body axis", PIN, "Big eye axis", ROD, pose_a=mates.pose(40, 0, 0, 0, 0, 0))[2]
    assert "b.Big eye is on another axis" in note


def test_shifted_pin_misses_by_its_shift():
    with pytest.raises(LookupError, match=r"off by 0\.300 mm"):
        pick("concentric", "Pin body axis", PIN, "Small eye axis", ROD, pose_a=mates.pose(40.3, 0, 0, 0, 0, 0))
    with pytest.raises(LookupError, match=r"off by 0\.011 mm"):
        pick("concentric", "Pin body axis", PIN, "Small eye axis", ROD, pose_a=mates.pose(40.011, 0, 0, 0, 0, 0))


def test_tilted_axis_misses():
    with pytest.raises(LookupError, match="off by"):
        pick("concentric", "Pin body axis", PIN, "Small eye axis", ROD, pose_a=mates.pose(40, 0, 0, 0.1, 0, 0))


def test_name_breaks_a_tie_and_a_tie_it_cannot_break_is_an_error():
    a, b, _ = pick("concentric", "Small eye axis", ROD, "Small eye axis", ROD)
    assert a.point[0] == b.point[0] == 40
    with pytest.raises(LookupError, match="more than one pair"):
        pick("concentric", "Eye axis", ROD, "Hole axis", ROD)


def test_named_face_and_distance():
    disc, wall = [flat(-5, 1, "Disc"), flat(-21, -1, "Disc", "Journal")], [flat(-22, 1, "Back wall"), flat(-34, -1, "Back wall")]
    a, b, _ = pick("distance", "Disc back face", disc, "Back wall front face", wall, distance=1.0)
    assert a.point[2] == -21 and b.point[2] == -22
    a, _, _ = pick("distance", "back face of Journal", disc, "Back wall front face", wall, distance=1.0)
    assert a.point[2] == -21
    with pytest.raises(LookupError, match=r"off by 16\.000 mm"):
        pick("distance", "Disc front face", disc, "Back wall front face", wall, distance=1.0)
    with pytest.raises(LookupError, match="names no feature"):
        pick("distance", "Web back face", disc, "Back wall front face", wall, distance=1.0)


def test_face_tie_is_an_error():
    both = [flat(1, 1, "Rib"), flat(-1, -1, "Rib")]
    with pytest.raises(LookupError, match="more than one pair"):
        pick("distance", "Rib face", both, "front plane", [], distance=1.0)


def test_role_planes_and_qualifier():
    assert pick("coincident", "front plane", [], "front plane", [], aligned=True)
    turned_over = mates.pose(0, 0, 0, 180, 0, 0)
    assert pick("coincident", "front plane", [], "front plane", [], pose_a=turned_over)
    with pytest.raises(LookupError, match="normals are opposed"):
        pick("coincident", "front plane", [], "front plane", [], pose_a=turned_over, aligned=True)
    with pytest.raises(LookupError, match="off by"):
        pick("parallel", "front plane", [], "top plane", [])


def test_drift_counts_shift_and_turn():
    assert mates.drift(HOME, mates.pose(0, 0.02, 0, 0, 0, 0), 50) == pytest.approx(0.02)
    assert mates.drift(HOME, mates.pose(0, 0, 0, 0, 0, 0.1), 50) == pytest.approx(50 * math.radians(0.1), rel=1e-3)


# --- Files a rerun may not overwrite ---

def test_a_file_changed_by_hand_is_kept(tmp_path):
    out = tmp_path / "x-a-v1.SLDPRT"
    assert saved.standing(out, "one", 0)[0] == "build"
    out.write_bytes(b"built")
    assert saved.standing(out, "one", 0)[0] == "skip"  # no record, newer than its source
    assert saved.standing(out, "one", float("inf"))[0] == "keep"  # no record, older: whose is it?
    saved.remember(out, "one")
    assert saved.standing(out, "one", float("inf"))[0] == "skip"
    assert saved.standing(out, "two", 0)[0] == "build"
    out.write_bytes(b"changed by hand")
    for source in ("one", "two"):
        assert saved.standing(out, source, 0) == ("keep", "changed in SolidWorks since the build")
