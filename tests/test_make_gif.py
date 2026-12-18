import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "vibe-modelling-skill" / "scripts"))
try:
    import make_gif  # needs pywin32 and Pillow, not SolidWorks
except ImportError as missing:
    raise unittest.SkipTest(f"make_gif needs {missing.name}")
import lint_spec  # noqa: E402

RADIAL = """ASSEMBLY: radial v1 · ground case · units mm · file radial5-engine-v1
COMPONENTS:
  case = crankcase v1
  piston1 = piston v1
  piston2 = piston v1
MATES:
  piston1.Piston body axis concentric case.Bore #1 axis
DRIVER: angle crank.front plane to case.right plane · 0° = up · positive = clockwise seen from the rear
EXPLODE:
  1. piston2 · outward along piston2.Piston body axis · 60
EXPECT: 3 components
"""


def close(a, b):
    return all(math.isclose(x, y, abs_tol=1e-9) for x, y in zip(a, b))


class DirectionTest(unittest.TestCase):
    def test_outward_is_parsed(self):
        spec, _ = lint_spec.read_assembly(RADIAL)
        step, instance, direction, mm = spec.explode[0]
        match = make_gif.OUTWARD.match(direction)
        self.assertEqual((step, instance, mm), (1, "piston2", 60))
        self.assertEqual(match.groups(), ("piston2", "Piston body"))

    def test_vector_from_axis_is_unit(self):
        self.assertTrue(close(make_gif.outward((0, 0, 2.5), (0, 0, 40)), (0, 0, 1)))

    def test_sign_points_away_from_origin(self):
        # a cylinder axis may come out either way round; the part decides which end is outward
        self.assertTrue(close(make_gif.outward((0, 1, 0), (0, -90, 0)), (0, -1, 0)))
        self.assertTrue(close(make_gif.outward((0, -1, 0), (0, 90, 0)), (0, 1, 0)))

    def test_square_to_origin_is_refused(self):
        with self.assertRaises(ValueError):
            make_gif.outward((1, 0, 0), (0, 50, 0))

    def test_radial_cylinder_at_72_degrees(self):
        angle = math.radians(90 + 72)  # cylinder 2 of 5, counter-clockwise from the top
        want = (math.cos(angle), math.sin(angle), 0)
        centre = tuple(70 * v for v in want)
        for axis in (want, tuple(-v for v in want)):
            vector = make_gif.outward(axis, centre)
            self.assertTrue(close(vector, want), vector)
        steps = make_gif.axis_steps(vector, 60)
        self.assertEqual([axis for axis, _ in steps], [0, 1])  # no Z step
        self.assertTrue(close([mm for _, mm in steps], (60 * want[0], 60 * want[1])))
        self.assertAlmostEqual(math.hypot(*(mm for _, mm in steps)), 60)

    def test_roles_and_signed_axes(self):
        self.assertEqual(make_gif.fixed_direction("up"), (0, 1, 0))
        self.assertEqual(make_gif.fixed_direction("left"), (-1, 0, 0))
        self.assertEqual(make_gif.fixed_direction("-Z"), (0, 0, -1))
        self.assertEqual(make_gif.axis_steps((0, 0, -1), 30), [(2, -30)])


RENDER_LINE = "RENDER: a.gif · 720 × 720 px · view isometric · turn 720° in 72 frames · explode 8 frames per step · hold 1 s · 60 ms per frame"


class FramePlanTest(unittest.TestCase):
    def setUp(self):
        spec, _ = lint_spec.read_assembly(RADIAL.replace("EXPECT:", "COLOURS:\n  crankcase = #7393bf\n  piston = #e8702a\n" + RENDER_LINE + "\nEXPECT:"))
        self.render = spec.render

    def test_a_turn_past_360_reuses_poses(self):
        turn, collapsed, explode = make_gif.frame_plan(self.render, {1})
        self.assertEqual((len(turn), len(set(turn))), (72, 36))
        self.assertEqual(collapsed, turn[0])
        self.assertEqual(len(explode), 8)

    def test_frames_are_saved_and_found_again(self):
        import tempfile
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder) / "frames"
            self.assertIsNone(make_gif.load_frame(folder, "turn-0"))
            make_gif.save_frame(folder, "turn-0", ((3, 4, 13, 9), Image.new("RGB", (10, 5), "red")))
            box, image = make_gif.load_frame(folder, "turn-0")
            self.assertEqual((box, image.size), ((3, 4, 13, 9), (10, 5)))


if __name__ == "__main__":
    unittest.main()
