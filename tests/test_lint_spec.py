import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "vibe-modelling-skill" / "scripts"))
import lint_spec  # noqa: E402

PLATE = (ROOT / "examples" / "motor-plate-v1.txt").read_text(encoding="utf-8")


class ExamplesTest(unittest.TestCase):
    def test_examples_are_clean(self):
        for path in sorted((ROOT / "examples").glob("*.txt")):
            with self.subTest(path.name):
                self.assertEqual(lint_spec.lint(path.read_text(encoding="utf-8")), ([], []))


class BrokenSpecTest(unittest.TestCase):
    def assert_error(self, text, fragment):
        errors, _ = lint_spec.lint(text)
        self.assertTrue(any(fragment in e for e in errors), errors)

    def test_missing_header(self):
        self.assert_error(PLATE.replace("ORIENTATION:", "NOTE:"), "missing ORIENTATION")

    def test_missing_version(self):
        self.assert_error(PLATE.replace("motor-plate v1", "motor-plate"), "no version")

    def test_missing_end_condition(self):
        self.assert_error(PLATE.replace("blind T, upward", "upward"), "no end condition")

    def test_single_slot_feature(self):
        self.assert_error(PLATE.replace("5. Corners: fillet R r · 4 vertical edges of Base", "5. Corners: fillet R r"), "fewer than 2 slots")

    def test_numbering(self):
        self.assert_error(PLATE.replace("5. Corners", "6. Corners"), "not numbered")

    def test_index_and_localized_references(self):
        self.assert_error(PLATE.replace("on top face of Base", "on Face2"), "index-based")
        self.assert_error(PLATE.replace("sketch on top plane", "sketch on Planta"), "localized plane")
        self.assert_error(PLATE.replace("4 vertical edges of Base", "4 vertical edges of Cut-Extrude1"), "CAD-generated")

    def test_undefined_and_unused_parameters(self):
        self.assert_error(PLATE.replace("hx=L/2−inset", "hx=L/2−margin"), "undefined margin")
        _, warnings = lint_spec.lint(PLATE.replace("r=3", "r=3  spare=1"))
        self.assertEqual(warnings, ["parameter spare is defined but never used"])

    def test_name_after_range_is_a_use_but_member_access_is_not(self):
        used = PLATE.replace("r=3", "r=3  half=1  d=2") + "\nsketch x 0..d/2 and -half..half\n"
        self.assertEqual(lint_spec.lint(used)[1], [])
        member = PLATE.replace("r=3", "r=3  shaft=1") + "\npin.shaft concentric block.Bore\n"
        self.assertEqual(lint_spec.lint(member)[1], ["parameter shaft is defined but never used"])

    def test_math_functions_are_not_parameters(self):
        text = PLATE.replace("r=3", "r=sqrt(9)*cos(radians(0))*min(1,pi)")
        self.assertEqual(lint_spec.lint(text), ([], []))

    def test_expect_needs_volume(self):
        self.assert_error(PLATE.replace("volume 33460.8 mm³", "volume not computed"), "no volume")

    def test_mid_plane_and_both_directions_are_errors(self):
        self.assert_error(PLATE.replace("blind T, upward", "mid-plane T"), "both ways")
        self.assert_error(PLATE.replace("blind T, upward", "blind T, both directions"), "both ways")

    def test_pattern_of_a_hole_needs_no_end_condition(self):
        text = PLATE.replace("5. Corners: fillet R r · 4 vertical edges of Base", "5. Copies: mirror of Mount hole · about right plane")
        self.assertEqual(lint_spec.lint(text)[0], [])

    def test_assembly_needs_its_headers(self):
        self.assert_error("ASSEMBLY: pivot v1 · ground block\nCOMPONENTS:\nEXPECT: 2 components", "missing MATES")

    def test_delta_needs_its_headers(self):
        self.assert_error("DELTA: motor-plate v1 → v2\nCHANGED: T 6 → 8\nEXPECT: bbox 100 × 60 × 8", "missing AFFECTED")


RENDERED = (ROOT / "docs" / "test-run-3" / "specs" / "engine-assembly-v1.txt").read_text(encoding="utf-8")


class AssemblyRenderTest(unittest.TestCase):
    def errors(self, text):
        return lint_spec.lint(text)[0]

    def assert_error(self, old, new, fragment):
        self.assertIn(old, RENDERED)
        errors = self.errors(RENDERED.replace(old, new))
        self.assertTrue(any(fragment in e for e in errors), errors)

    def test_test_run_3_is_clean_and_read(self):
        self.assertEqual(self.errors(RENDERED), [])
        spec, _ = lint_spec.read_assembly(RENDERED)
        self.assertEqual(spec.file, "engine-assembly-v1")
        self.assertEqual(spec.driver, ("crank", "frame"))
        self.assertEqual(spec.explode[1], (2, "piston", "+Y", 70))
        self.assertEqual(spec.colours["frame"][3], 0.45)
        self.assertEqual(spec.render.view, "isometric")
        self.assertEqual((spec.render.turn, spec.render.turn_frames, spec.render.hold), (360, 36, 1))

    def test_malformed_colour(self):
        self.assert_error("piston = #d1d1cc", "piston = d1d1cc", "colour is not")
        self.assert_error("· transparent 0.45", "· transparent 1.5", "outside 0..1")

    def test_colour_part_not_in_components(self):
        self.assert_error("piston = #d1d1cc", "pistons = #d1d1cc", "pistons is not a part")

    def test_part_without_colour(self):
        self.assert_error("  piston = #d1d1cc\n", "", "piston has no COLOURS")

    def test_malformed_render(self):
        self.assert_error("view isometric", "view sideways", "RENDER field")
        self.assert_error(" · hold 1 s", "", "RENDER needs 7 fields")

    def test_colours_and_render_go_together(self):
        render = next(line for line in RENDERED.splitlines() if line.startswith("RENDER"))
        self.assert_error(render + "\n", "", "COLOURS without RENDER")

    def test_render_needs_driver_and_explode(self):
        driver = next(line for line in RENDERED.splitlines() if line.startswith("DRIVER"))
        self.assert_error(driver + "\n", "", "RENDER without a DRIVER")
        self.assert_error(driver, "DRIVER: none", "there is no DRIVER")
        self.assert_error("explode 15 frames", "explode 0 frames", "0 frames per step")
        self.assert_error("in 36 frames", "in 0 frames", "both be 0")

    def test_optional_cutaway_and_orbit(self):
        spec, errors = lint_spec.read_assembly(RENDERED.replace("ms per frame", "ms per frame · cutaway frame, pin · orbit 90°"))
        self.assertEqual(errors, [])
        self.assertEqual((spec.render.cutaway, spec.render.orbit), (("frame", "pin"), 90))
        self.assert_error("ms per frame", "ms per frame · orbit 90° · cutaway frame", "RENDER needs 7 fields")
        self.assert_error("ms per frame", "ms per frame · cutaway ghost", "ghost is not in COMPONENTS")

    def test_placed_parts_have_no_mates(self):
        static = ("ASSEMBLY: s v1 · ground block\nCOMPONENTS:\n  block = b v1\n  cap = c v1\nMATES:\n  block.Bore concentric block.Bore\n"
                  "PLACED:\n  cap · at (0, -5.5, 12) mm · rotated (0, 90, 0)°\nEXPECT: 2 components")
        self.assertEqual(self.errors(static), [])
        self.assertTrue(any("also has mates" in e for e in self.errors(static.replace("block.Bore concentric block.Bore", "cap.Bore concentric block.Bore"))))
        self.assert_error("EXPECT:", "PLACED:\n  pin at 0, 0, 0\nEXPECT:", "placement is not")
        self.assert_error("EXPECT:", "PLACED:\n  ghost · at (0, 0, 0) mm\nEXPECT:", "ghost is not in COMPONENTS")
        self.assert_error("EXPECT:", "PLACED:\n  frame · at (0, 0, 0) mm\nEXPECT:", "also has mates")

    def test_outward_along(self):
        self.assertEqual(self.errors(RENDERED.replace("1. pin · +Z", "1. pin · outward along piston.Piston body axis")), [])
        self.assert_error("1. pin · +Z", "1. pin · outward along pistons.Piston body axis", "pistons is not in COMPONENTS")
        self.assert_error("1. pin · +Z", "1. pin · outward along piston.Piston body", "explode step is not")
        self.assert_error("1. pin · +Z", "1. pin · sideways", "explode step is not")


if __name__ == "__main__":
    unittest.main()
