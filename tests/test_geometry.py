import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "vibe-modelling-skill" / "scripts"))
import geometry  # noqa: E402

BUSHING_PROFILE = "4,0 11.5,0 12,0.5 12,3.5 11.5,4 6,4 6,19.5 5.5,20 4,20"


class PlateTest(unittest.TestCase):
    def test_motor_plate_matches_solidworks(self):
        # test run 1, test 5: SolidWorks measured 33460.8 mm³
        bbox, volume = geometry.plate(100, 60, 6, corner_r=3, holes=["4x5.5", "16,22:4"])
        self.assertEqual(bbox, (100, 60, 6))
        self.assertAlmostEqual(volume, 33460.8, places=1)

    def test_blind_hole_deeper_than_plate_is_clamped(self):
        _, through = geometry.plate(10, 10, 2, holes=["4"])
        _, blind = geometry.plate(10, 10, 2, holes=["4:5"])
        self.assertAlmostEqual(through, blind)


class RevolveTest(unittest.TestCase):
    def test_bushing_matches_solidworks(self):
        # test run 1, test 4: SolidWorks measured 2590.6 mm³
        bbox, volume = geometry.revolve(geometry.parse_profile(BUSHING_PROFILE))
        self.assertEqual(bbox, (24, 20, 24))
        self.assertAlmostEqual(volume, 2590.6, places=1)

    def test_point_order_does_not_matter(self):
        points = geometry.parse_profile(BUSHING_PROFILE)
        self.assertAlmostEqual(geometry.revolve(points)[1], geometry.revolve(points[::-1])[1])

    def test_cylinder(self):
        _, volume = geometry.revolve([(0, 0), (5, 0), (5, 10), (0, 10)])
        self.assertAlmostEqual(volume, math.pi * 25 * 10)


class ChecksTest(unittest.TestCase):
    def test_bolt_circle_overlap(self):
        gap, centers = geometry.bolt_circle(10, 6, 6)
        self.assertLess(gap, 0)
        self.assertEqual(len(centers), 6)

    def test_bolt_circle_coordinates(self):
        _, centers = geometry.bolt_circle(60, 4, 6.6, start_deg=45)
        self.assertAlmostEqual(centers[0][0], 21.213, places=3)
        self.assertAlmostEqual(centers[0][1], 21.213, places=3)

    def test_test3_bolt_circle_falls_off_plate(self):
        # test run 1, test 3: Ø60 BC with M6 clearance on a 50 × 30 plate
        self.assertGreater(60 / 2 + 6.6 / 2, 30 / 2)

    def test_motor_plate_edge_distance(self):
        # test run 1, test 5: 8 mm inset, Ø5.5 = 1.45 × Ø, below the bolted minimum
        ok, message = geometry.edge_ok(5.5, 8, "machined", bolted=True)
        self.assertFalse(ok)
        self.assertIn("1.45", message)
        self.assertTrue(geometry.edge_ok(5.5, 8, "machined")[0])

    def test_sheet_edge_needs_thickness(self):
        with self.assertRaises(ValueError):
            geometry.edge_ok(5, 10, "sheet")
        self.assertTrue(geometry.edge_ok(5, 6, "sheet", thickness=1.5)[0])

    def test_wall(self):
        self.assertEqual(geometry.wall(12, 8), 2)

    def test_cli_exit_codes(self):
        self.assertEqual(geometry.main(["wall", "--outer", "12", "--inner", "8", "--process", "fdm"]), 0)
        self.assertEqual(geometry.main(["wall", "--outer", "10", "--inner", "8", "--process", "fdm"]), 1)
        self.assertEqual(geometry.main(["revolve", "--profile", "-1,0 2,0 2,1"]), 2)


HOLES = [(0, 0, 6), (0, 34, 8)]


class ProfileTest(unittest.TestCase):
    def test_circle_and_rectangle(self):
        bbox, volume = geometry.profile("5,0; A 5,0 c 0,0 ccw", 2)
        self.assertAlmostEqual(volume, math.pi * 25 * 2)
        self.assertEqual(tuple(round(v, 6) for v in bbox), (10, 10, 2))
        self.assertAlmostEqual(geometry.profile("0,0; L 4,0; L 4,3; L 0,3", 2)[1], 24)

    def test_link_rod_v1_hull_of_two_eyes(self):
        # SolidWorks measures radial5-link-rod-v1.SLDPRT at 3965.831; its spec EXPECT (3966.1) was hand-computed
        low, high = geometry.tangent_points((0, 0), 6, (0, 34), 7)[1]
        outline = "%r,%r; L %r,%r; A %r,%r c 0,34 ccw; L %r,%r; A %r,%r c 0,0 ccw" % (
            *low, *high, -high[0], high[1], -low[0], low[1], *low)
        bbox, volume = geometry.profile(outline, 8, HOLES, 0.5)
        self.assertEqual(tuple(round(v, 6) for v in bbox), (14, 47, 8))
        self.assertAlmostEqual(volume, 3965.831, delta=0.1)

    def test_link_rod_v2_tapered_shank(self):
        # radial5-link-rod-v2.delta EXPECT: body 3344.2, with holes and chamfers 2704.4
        def meet(cz, r):  # shank edge x = 3 + z/34 with the circle of radius r at (0, cz)
            a, b, c = 1 / 34 ** 2 + 1, 6 / 34 - 2 * cz, 9 + cz * cz - r * r
            return [(3 + z / 34, z) for z in ((-b + s * math.sqrt(b * b - 4 * a * c)) / (2 * a) for s in (1, -1))]
        low = max(meet(0, 6), key=lambda p: p[1])
        high = min(meet(34, 7), key=lambda p: p[1])
        outline = "%r,%r; L %r,%r; A %r,%r c 0,34 ccw; L %r,%r; A %r,%r c 0,0 ccw" % (
            *low, *high, -high[0], high[1], -low[0], low[1], *low)
        self.assertAlmostEqual(geometry.profile(outline, 8)[1], 3344.2, delta=0.05)
        self.assertAlmostEqual(geometry.profile(outline, 8, HOLES, 0.5)[1], 2704.4, delta=0.1)

    def test_tangent_points_are_on_both_circles(self):
        for (x1, y1), (x2, y2) in geometry.tangent_points((0, 0), 6, (0, 34), 7):
            self.assertAlmostEqual(math.hypot(x1, y1), 6)
            self.assertAlmostEqual(math.hypot(x2, y2 - 34), 7)
            self.assertAlmostEqual((x2 - x1) * x1 + (y2 - y1) * y1, 0)  # line is perpendicular to the radius

    def test_bad_arc_is_refused(self):
        with self.assertRaises(ValueError):
            geometry.parse_outline("0,0; A 1,1 ccw")


if __name__ == "__main__":
    unittest.main()
