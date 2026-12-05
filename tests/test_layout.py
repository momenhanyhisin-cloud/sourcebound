import json
import unittest

import support
from sourcebound import rules_builtin as rb
from sourcebound.rules_builtin import _munsell_contrast


def layout(**overrides):
    base = json.loads((support.FIXTURES / "layout_a0.json").read_text())
    base.update(overrides)
    return base


def ctx(text, spec):
    return rb.Context(text=text, path="candidate", config=support.pack(), layout=spec)


class ContrastTests(unittest.TestCase):
    def test_near_black_on_white_is_very_high(self):
        self.assertGreater(_munsell_contrast("#1A1A1A", "#FFFFFF"), 15)

    def test_amber_on_white_is_low(self):
        self.assertLess(_munsell_contrast("#D97706", "#FFFFFF"), 4.5)

    def test_bad_colour_format_raises(self):
        with self.assertRaises(ValueError):
            _munsell_contrast("#12345", "#FFFFFF")


class LayoutRuleTests(unittest.TestCase):
    def test_a0_fonts_pass_with_measurement_tolerance(self):
        self.assertEqual(rb.r10_fonts(ctx("", layout())), [])

    def test_body_below_floor_is_caught(self):
        spec = layout(fonts=[{"role": "title", "pt": 99.8}, {"role": "section", "pt": 47.9},
                             {"role": "body", "pt": 24.0}, {"role": "caption", "pt": 21.9}])
        findings = rb.r10_fonts(ctx("", spec))
        self.assertEqual([f.rule for f in findings], ["R10"])
        self.assertIn("body", findings[0].message)

    def test_missing_role_is_caught(self):
        spec = layout(fonts=[{"role": "title", "pt": 100}])
        self.assertGreaterEqual(len(rb.r10_fonts(ctx("", spec))), 1)

    def test_page_size_mismatch(self):
        spec = layout(page={"format": "A0", "width_mm": 594, "height_mm": 841, "pages": 1})
        findings = rb.r09_page(ctx("", spec))
        self.assertTrue(findings)
        self.assertEqual({f.rule for f in findings}, {"R09"})

    def test_two_pages_rejected(self):
        spec = layout(page={"format": "A0", "width_mm": 841, "height_mm": 1189, "pages": 2})
        self.assertTrue(rb.r09_page(ctx("", spec)))

    def test_colour_outside_palette(self):
        spec = layout(colours={"text": "#4A4A4A", "background": "#FFFFFF"}, colours_by_usage=[])
        findings = rb.r12_palette(ctx("", spec))
        self.assertEqual([f.rule for f in findings], ["R12"])

    def test_measured_grey_is_caught_even_when_not_declared(self):
        # This is the real deviation in the delivered artwork: a fourth grey.
        spec = layout(colours_by_usage=[{"colour": "#4A4A4A", "share": 0.294}])
        findings = rb.r12_palette(ctx("", spec))
        self.assertEqual(len(findings), 1)
        self.assertIn("#4A4A4A", findings[0].message)

    def test_tracing_colour_only_is_not_flagged(self):
        spec = layout(colours_by_usage=[{"colour": "#FF00FF", "share": 0.001}])
        self.assertEqual(rb.r12_palette(ctx("", spec)), [])

    def test_line_height_out_of_range(self):
        spec = layout(line_height=1.6)
        self.assertIn("R11", [f.rule for f in rb.r11_contrast(ctx("", spec))])

    def test_low_contrast_body(self):
        spec = layout(colours={"text": "#D97706", "background": "#FFFFFF"})
        self.assertIn("contrast", rb.r11_contrast(ctx("", spec))[0].message)

    def test_too_many_figures(self):
        spec = layout(figures=[{"id": f"f{i}"} for i in range(6)])
        self.assertIn("R14", [f.rule for f in rb.r14_counts(ctx(support.reading("a0_reading.txt"), spec))])

    def test_decorative_gradient_limit(self):
        spec = layout(decor={"gradients": 2, "decorative_illustrations": 0})
        self.assertIn("R13", [f.rule for f in rb.r13_decor(ctx("", spec))])

    def test_shadow_is_banned(self):
        spec = layout(decor={"shadows": 1})
        self.assertIn("shadows", rb.r13_decor(ctx("", spec))[0].message)

    def test_body_word_budget(self):
        text = " ".join(["word"] * 500)
        findings = rb.r14_counts(ctx(text, layout()))
        self.assertTrue(any("words" in f.message for f in findings))


if __name__ == "__main__":
    unittest.main()