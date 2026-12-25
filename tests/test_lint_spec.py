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
RENDERED = RENDERED.replace("transparent 0.45", "see-through")  # as the old spec is written today


class AssemblyRenderTest(unittest.TestCase):
    def errors(self, text):
        return lint_spec.lint(text)[0]

    def assert_error(self, old, new, fragment):
        self.assertIn(old, RENDERED)
        errors = self.errors(RENDERED.replace(old, new))
        self.assertTrue(any(fragment in e for e in errors), errors)

    def test_test_run_3_is_clean_and_read(self):
        # an older spec: it gives no poses, which only linting minds
        self.assertEqual(self.errors(RENDERED), [f"{i} has no PLACED line (its pose at DRIVER 0°)"
                                                 for i in ("crank", "rod", "pin", "piston")])
        spec, errors = lint_spec.read_assembly(RENDERED)
        self.assertEqual(errors, [])
        self.assertEqual(spec.file, "engine-assembly-v1")
        self.assertEqual(spec.driver, ("crank", "frame"))
        self.assertEqual(spec.explode[1], (2, "piston", "+Y", 70))
        self.assertEqual((spec.colours["frame"][3], spec.colours["piston"][3]), (1, 0))
        self.assertEqual(spec.render, lint_spec.Render(spec.render.file))  # its size, frames and times are ignored

    def test_malformed_colour(self):
        self.assert_error("piston = #d1d1cc", "piston = d1d1cc", "colour is not")
        self.assert_error("· see-through", "· transparent 0.45", "'transparent <n>' is now 'see-through'")
        self.assert_error("· see-through", "· see-through 0.45", "colour is not")

    def test_colour_part_not_in_components(self):
        self.assert_error("piston = #d1d1cc", "pistons = #d1d1cc", "pistons is not a part")

    def test_part_without_colour(self):
        self.assert_error("  piston = #d1d1cc\n", "", "piston has no COLOURS")

    def test_malformed_render(self):
        self.assert_error("view isometric", "view sideways", "RENDER field")
        self.assert_error("view isometric", "view from (0, 0, 0)", "RENDER field")
        self.assert_error("view isometric", "view from (1, 2)", "RENDER field")
        self.assert_error("ms per frame", "ms per frame · cutaway x", "RENDER field 'cutaway x'")
        self.assert_error("RENDER: ", "RENDER: view front · ", "not <file>.gif")

    def test_colours_and_render_go_together(self):
        render = next(line for line in RENDERED.splitlines() if line.startswith("RENDER"))
        self.assert_error(render + "\n", "", "COLOURS without RENDER")

    def render(self, fields):
        line = next(line for line in RENDERED.splitlines() if line.startswith("RENDER"))
        spec, errors = lint_spec.read_assembly(RENDERED.replace(line, "RENDER: a.gif" + fields))
        self.assertEqual(errors, [])
        return spec.render

    def test_render_line(self):
        self.assertEqual(self.render(""), lint_spec.Render("a.gif", (1, 1, 1), None, 360))
        self.assertEqual(self.render(" · view top · turn 100°"), lint_spec.Render("a.gif", (0, 1, 0), None, 100))
        self.assertEqual(self.render(" · view from (0.4, −0.3, 1) to (1, 0, 0)"),
                         lint_spec.Render("a.gif", (0.4, -0.3, 1), (1, 0, 0), 360))
        self.assertEqual(self.render(" · view front to right").view_to, (1, 0, 0))

    def test_older_render_line(self):
        old = " · 800 × 800 px · view front · section −4.5 mm · turn %s° in 36 frames · explode 10 frames per step · hold 1 s · 70 ms per frame"
        self.assertEqual(self.render(old % 90), lint_spec.Render("a.gif", (0, 0, 1), None, 90))
        self.assertEqual(self.render(old % 720).turn, 360)

    def test_every_instance_but_the_ground_part_is_placed(self):
        spec = ("ASSEMBLY: s v1 · ground block\nCOMPONENTS:\n  block = b v1\n  cap = c v1\nMATES:\n  cap.Bore concentric block.Bore\n"
                "PLACED:\n  cap · at (0, −5.5, 12) mm · rotated (0, -90, 0)°\nEXPECT: 2 components")
        self.assertEqual(self.errors(spec), [])
        self.assertEqual(lint_spec.read_assembly(spec)[0].placed, {"cap": (0, -5.5, 12, 0, -90, 0)})
        self.assertIn("cap has no PLACED line", self.errors(spec.replace("  cap · at (0, −5.5, 12) mm · rotated (0, -90, 0)°\n", ""))[0])
        self.assertIn("ground is not an instance", self.errors(spec.replace("ground block", "ground base"))[0])
        self.assert_error("EXPECT:", "PLACED:\n  pin at 0, 0, 0\nEXPECT:", "placement is not")
        self.assert_error("EXPECT:", "PLACED:\n  ghost · at (0, 0, 0) mm\nEXPECT:", "ghost is not in COMPONENTS")
        self.assert_error("EXPECT:", "PLACED:\n  pin · at (0, 0, 0) mm\n  pin · at (0, 0, 1) mm\nEXPECT:", "pin placed twice")
        self.assert_error("EXPECT:", "PLACED:\n  frame · at (0, 0, 0) mm\nEXPECT:", "frame is the ground part")

    def test_outward_along(self):
        outward = RENDERED.replace("1. pin · +Z", "1. pin · outward along piston.Piston body axis")
        self.assertEqual(lint_spec.read_assembly(outward)[1], [])
        self.assert_error("1. pin · +Z", "1. pin · outward along pistons.Piston body axis", "pistons is not in COMPONENTS")
        self.assert_error("1. pin · +Z", "1. pin · outward along piston.Piston body", "explode step is not")
        self.assert_error("1. pin · +Z", "1. pin · sideways", "explode step is not")


if __name__ == "__main__":
    unittest.main()
