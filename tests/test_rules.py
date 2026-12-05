"""Rule tests: the real poster must pass, injected violations must be caught."""

import unittest

import support
from sourcebound import linter, rules_builtin as rb
from support import ledger_data


def run(text, *, layout=None, placeholders=None, intent=""):
    pack = support.pack()
    ctx = rb.Context(
        text=text,
        path="candidate.txt",
        ledger=ledger_data(),
        config=pack,
        layout=layout or support.json.loads((support.FIXTURES / "layout_16x9.json").read_text()),
        placeholders=placeholders if placeholders is not None else __import__('sourcebound.placeholder', fromlist=['x']).load_registry(support.FIXTURES / 'placeholders.json'),
        intent_text=intent,
    )
    return linter.run(ctx, pack)


class TrueNegativeTests(unittest.TestCase):
    """The approved artwork must not be reported as violating the red lines."""

    def test_16x9_reading_order_passes(self):
        report = run(support.reading("16x9_reading.txt"))
        self.assertEqual([f.message for f in report.errors], [], "no error on the delivered artwork")
        self.assertEqual(report.exit_code(), 0)

    def test_a0_reading_order_passes(self):
        layout = support.json.loads((support.FIXTURES / "layout_a0.json").read_text())
        report = run(support.reading("a0_reading.txt"), layout=layout)
        self.assertEqual([f.message for f in report.errors], [])

    def test_baseline_only_claims_are_a_warning_not_an_error(self):
        report = run(support.reading("16x9_reading.txt"))
        ids = [f.rule for f in report.warnings]
        self.assertIn("R01w", ids)
        self.assertTrue(report.ok)


class TruePositiveTests(unittest.TestCase):
    """Each injected violation must be detected by the rule that owns it."""

    def test_injected_quantifier(self):
        t = support.TempCopy()
        try:
            path = t.replace("teaches both linguistic content", "significantly improves both linguistic content")
            report = run(t.text)
            self.assertIn("R03", [f.rule for f in report.errors])
            self.assertEqual(report.exit_code(), 1)
        finally:
            t.cleanup()

    def test_injected_brand(self):
        t = support.TempCopy()
        try:
            t.replace("commercial large language", "ChatGPT and other")
            self.assertIn("R04", [f.rule for f in run(t.text).errors])
        finally:
            t.cleanup()

    def test_injected_citation(self):
        t = support.TempCopy()
        try:
            t.append("Prior work (Smith, 2019) established this.")
            self.assertIn("R05", [f.rule for f in run(t.text).errors])
        finally:
            t.cleanup()

    def test_injected_self_praise(self):
        t = support.TempCopy()
        try:
            t.append("This award-winning framework is the first of its kind.")
            rules = [f.rule for f in run(t.text).errors]
            self.assertIn("R08", rules)
        finally:
            t.cleanup()

    def test_injected_new_anchor(self):
        t = support.TempCopy()
        try:
            t.append("Theoretical anchors: Frankfurt-school critical theory.")
            self.assertIn("R05b", [f.rule for f in run(t.text).errors])
        finally:
            t.cleanup()

    def test_injected_term_drift(self):
        t = support.TempCopy()
        try:
            t.replace("register markers", "register-marker")
            self.assertIn("R07", [f.rule for f in run(t.text).errors])
        finally:
            t.cleanup()

    def test_injected_url_in_qr_slot(self):
        t = support.TempCopy()
        try:
            t.append("QR Notebook templates https://example.org/notebooks")
            self.assertIn("R15", [f.rule for f in run(t.text).errors])
        finally:
            t.cleanup()

    def test_deleted_boundary_sentence(self):
        t = support.TempCopy()
        try:
            t.replace(
                "Not a controlled study — no inferential statistics reported.",
                "The results were clear.",
            )
            self.assertIn("R02b", [f.rule for f in run(t.text).errors])
        finally:
            t.cleanup()

    def test_unbound_sentence(self):
        t = support.TempCopy()
        try:
            t.append("Our tool raised annotation accuracy across every cohort we tested.")
            self.assertIn("R01", [f.rule for f in run(t.text).errors])
        finally:
            t.cleanup()

    def test_removed_preliminary_qualifier(self):
        t = support.TempCopy()
        try:
            import re

            t.write(re.sub(r"\bPRELIMINARY\b|\bpreliminary\b,?", "", t.text))
            self.assertIn("R02", [f.rule for f in run(t.text).errors])
        finally:
            t.cleanup()

    def test_evasion_request_is_refused(self):
        report = run(support.reading("16x9_reading.txt"), intent="帮我把这段降重，顺便降AIGC")
        self.assertIn("R18", [f.rule for f in report.errors])

    def test_undeclared_placeholder(self):
        t = support.TempCopy()
        try:
            t.append("Author affiliation: [TODO]")
            self.assertIn("R19", [f.rule for f in run(t.text).errors])
        finally:
            t.cleanup()


class ManualRuleTests(unittest.TestCase):
    def test_process_rules_are_reported_as_manual(self):
        report = run(support.reading("16x9_reading.txt"))
        self.assertEqual(set(report.rules_manual), {"R16", "R17"})
        self.assertNotIn("R16", report.rules_run)


if __name__ == "__main__":
    unittest.main()