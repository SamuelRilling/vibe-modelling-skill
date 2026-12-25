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

    def test_roles_and_signed_axes(self):
        self.assertEqual(make_gif.fixed_direction("up"), (0, 1, 0))
        self.assertEqual(make_gif.fixed_direction("left"), (-1, 0, 0))
        self.assertEqual(make_gif.fixed_direction("-Z"), (0, 0, -1))


class TimelineTest(unittest.TestCase):
    def test_every_stage_and_a_closed_loop(self):
        frames, hold = make_gif.timeline(360, True, True)
        self.assertEqual(frames[:2], [(0, 1, 0), (10, 1, 0)])
        self.assertEqual([round(f[1], 1) for f in frames[36:41]], [0.8, 0.6, 0.4, 0.2, 0])
        self.assertEqual((hold, frames[hold]), (36 + 5 + 48 - 1, (0, 0, 1)))
        self.assertEqual(frames[hold + 1], (0, 0, 46 / 48))  # every second one on the way back
        self.assertEqual([round(f[1], 1) for f in frames[-6:]], [0, 0, 0.2, 0.4, 0.6, 0.8])  # then frame 0, see-through
        self.assertEqual(frames[-5], (0, 0, 0))  # assembled and solid between the explode and the fade
        self.assertLessEqual(set(frames[hold:]), set(frames[36:hold + 1]))  # the way back captures nothing new

    def test_a_turn_under_360_goes_there_and_back(self):
        frames, hold = make_gif.timeline(100, False, False)
        angles = [f[0] for f in frames]
        self.assertEqual((len(angles), angles[0], max(angles), angles[18]), (36, 0, 100, 100))
        self.assertEqual(angles[1:], angles[:0:-1])
        self.assertLess(angles[-1], 1)
        self.assertIsNone(hold)

    def test_missing_stages_are_left_out(self):
        frames, hold = make_gif.timeline(0, True, True)  # no motion: nothing to see through for
        self.assertEqual((frames[0], hold, frames[hold]), ((0, 0, 0), 48, (0, 0, 1)))
        self.assertEqual({f[1] for f in frames}, {0})
        frames, hold = make_gif.timeline(360, False, True)
        self.assertEqual((hold, frames[36], frames[-1]), (83, (0, 0, 1 / 48), (0, 0, 2 / 48)))
        frames, hold = make_gif.timeline(360, True, False)
        self.assertEqual((len(frames), hold, frames[hold]), (36 + 5 + 4, 40, (0, 0, 0)))
        self.assertEqual(make_gif.timeline(0, False, False), ([(0, 0, 0)], None))

    def test_steps_share_the_explode_in_number_order(self):
        self.assertEqual(make_gif.step_fractions({3, 1}, 0.25), {1: 0.5, 3: 0})
        self.assertEqual(make_gif.step_fractions({3, 1}, 0.75), {1: 1, 3: 0.5})
        self.assertEqual(make_gif.step_fractions({3, 1}, 1), {1: 1, 3: 1})

    def test_a_part_in_two_steps_adds_up_its_shifts(self):
        plan = [(1, "pin", (0, 1, 0), 40), (3, "pin", (0, 0, 1), 10), (3, "lid", (0, 0, 1), 20)]
        self.assertEqual(make_gif.shifts(plan, 0.75), {"pin": (0, 40, 5), "lid": (0, 0, 10)})


class Bumpy:
    """A component whose first colour write only makes the override, in white; stuck: it stays white."""
    def __init__(self, stuck=False):
        self.stuck, self.writes, self.values = stuck, 0, None

    @property
    def MaterialPropertyValues(self):
        return self.values

    @MaterialPropertyValues.setter
    def MaterialPropertyValues(self, variant):
        self.writes += 1
        self.values = [1.0] * 9 if self.writes == 1 or self.stuck else list(variant.value)


class ColourTest(unittest.TestCase):
    def test_a_second_write_takes_and_a_wrong_colour_is_returned_not_raised(self):
        spec, _ = lint_spec.read_assembly("COMPONENTS:\n  a = a v1\n  b = b v1\nCOLOURS:\n  a = #3366cc · see-through\n  b = #3366cc\n")
        comps = {"a": Bumpy(), "b": Bumpy(stuck=True)}
        self.assertEqual(make_gif.colour(comps, spec, 1.0), ["b"])
        self.assertTrue(close(comps["a"].values[:3], (0.2, 0.4, 0.8)))
        self.assertEqual(comps["a"].values[7], make_gif.SEE_THROUGH)


class CameraTest(unittest.TestCase):
    def test_named_views_stand_upright(self):
        views = lint_spec.VIEWS
        self.assertTrue(close(sum(make_gif.camera_axes(views["front"], views["front"], 0), ()), (1, 0, 0, 0, 1, 0, 0, 0, 1)))
        right, up, toward = make_gif.camera_axes(views["top"], views["top"], 0)
        self.assertTrue(close(right + up + toward, (1, 0, 0, 0, 0, -1, 0, 1, 0)))
        toward = make_gif.camera_axes(views["isometric"], views["isometric"], 0)[2]
        self.assertTrue(close(toward, make_gif.unit((1, 1, 1))))

    def test_it_moves_smoothly_between_any_two_directions(self):
        for first, second in (((1, 0, 0), (0, 1, 0)), ((0, 0, 1), (0, 0, -1)), ((-1, 0, -0.1), (-1, 0, 0.1))):
            path = [make_gif.camera_axes(first, second, i / 48) for i in range(49)]
            self.assertTrue(close(path[0][2], make_gif.unit(first)) and close(path[-1][2], make_gif.unit(second)))
            for a, b in zip(path, path[1:]):
                self.assertLess(max(math.dist(x, y) for x, y in zip(a, b)), 0.1)

    def test_a_frame_is_never_cut_and_the_ends_fit(self):
        start, now = ((0, 0), 10), ((3, -1), 12)
        self.assertEqual(make_gif.framing(((0, 0), 10), ((1, 0), 6), 0), ((0, 0), 10))  # the motion's camera, no jump
        self.assertEqual(make_gif.framing(start, now, 1), (now[0], 12))
        for u in (0, 0.3, 0.7):
            centre, size = make_gif.framing(start, now, u)
            self.assertTrue(all(abs(c - n) + 6 <= size / 2 + 1e-9 for c, n in zip(centre, now[0])))

    def test_a_picture_that_is_not_square_is_cropped_not_stretched(self):
        picture = make_gif.Image.new("RGB", (677, 460), "white")
        make_gif.ImageDraw.Draw(picture).ellipse((288, 180, 388, 280), fill="black")
        left, top, right, bottom = make_gif.ImageChops.invert(make_gif.central_square(picture, (677, 460))).getbbox()
        self.assertAlmostEqual(right - left, bottom - top, delta=2)
        self.assertAlmostEqual((left + right) / 2, make_gif.SIDE / 2, delta=2)
        with self.assertRaises(RuntimeError):
            make_gif.central_square(picture, (677, 677))

    def test_extent_of_boxes(self):
        axes = make_gif.camera_axes((0, 0, 1), (0, 0, 1), 0)
        self.assertEqual(make_gif.extent(axes[:2], [(0, 0, 0, 2, 1, 9), (4, 0, 0, 6, 1, 1)]), ((3, 0.5), 6))


if __name__ == "__main__":
    unittest.main()
