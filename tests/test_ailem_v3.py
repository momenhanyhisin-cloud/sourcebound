"""v3 pack and the published notebooks: the submission candidate must stay clean.

v6 is the poster the author intends to submit. These tests pin three things the
v3 amendments could otherwise erode:

* the artwork still passes, with the font-floor and palette deviations reported
  rather than tuned away;
* the tightened checks (A8) really fire when the published address or an
  evidence sentence is removed;
* the notebooks the poster now points at exist, carry input cells, and ship no
  cached outputs.

The Wolfram evaluation itself is not reproduced here - it needs a kernel. What
it reported is recorded in notebooks/ailem2027/VERIFICATION.md.
"""

import json
import re
import unittest

import support
from sourcebound import cli, ledger as ledger_mod, linter, placeholder
from sourcebound import rules_builtin as rb

PACK_V3 = support.ROOT / "rules" / "ailem2027_v3.json"
LAYOUT_V6 = support.FIXTURES / "layout_16x9_v6.json"
PLACEHOLDERS_V6 = support.FIXTURES / "placeholders_v6.json"
NOTEBOOKS = support.ROOT / "notebooks" / "ailem2027"

NOTEBOOK_URL = (
    "github.com/momenhanyhisin-cloud/sourcebound/tree/main/notebooks/ailem2027"
)


def v6_text() -> str:
    return support.reading("v6_reading.txt")


def v6_ledger() -> dict:
    return ledger_mod.build(
        str(support.FIXTURES / "v6_reading.txt"),
        [str(support.FIXTURES / "handover_memo.txt")],
    )


def run_v6(text: str) -> linter.Report:
    pack = linter.load_pack(PACK_V3)
    ctx = rb.Context(
        text=text,
        path="v6.txt",
        ledger=v6_ledger(),
        config=pack,
        layout=json.loads(LAYOUT_V6.read_text(encoding="utf-8")),
        placeholders=placeholder.load_registry(PLACEHOLDERS_V6),
    )
    return linter.run(ctx, pack)


class V3PackTests(unittest.TestCase):
    def test_pack_carries_eight_amendments(self):
        pack = linter.load_pack(PACK_V3)
        self.assertEqual(pack["name"], "ailem2027/poster/v3")
        self.assertEqual(
            [a["id"] for a in pack["amendments"]],
            ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"],
        )

    def test_a7_removes_the_placeholder_count_not_the_live_link_check(self):
        pack = linter.load_pack(PACK_V3)
        self.assertEqual(pack["content"]["qr_slots"], 0)
        self.assertIn("R15", pack["rules"])
        # The first half of R15 is untouched: a URL inside a declared slot errors.
        ctx = rb.Context(
            text="QR placeholder\nhttps://example.org/x\n",
            path="slot.txt",
            config=pack,
        )
        self.assertEqual([f.rule for f in rb.r15_qr_links(ctx)], ["R15"])

    def test_a8_tightens_the_required_strings_and_code_markers(self):
        pack = linter.load_pack(PACK_V3)
        required = [r["text"] for r in pack["content"]["required_strings"]]
        self.assertIn(NOTEBOOK_URL, required)
        self.assertIn("StringCases[", pack["content"]["code_markers"])

    def test_a6_keeps_the_word_cap_and_reports_both_scopes(self):
        pack = linter.load_pack(PACK_V3)
        self.assertEqual(pack["layout"]["count_limits"]["body_words_max"], 650)
        a6 = next(a for a in pack["amendments"] if a["id"] == "A6")
        self.assertEqual(a6["measured"]["v5_words_old_scope"], 712)
        self.assertEqual(a6["measured"]["v5_words_new_scope"], 633)
        self.assertEqual(a6["measured"]["v6_words_new_scope"], 644)

    def test_font_floors_are_not_lowered(self):
        pack = linter.load_pack(PACK_V3)
        floors = pack["layout"]["font_minima_pt_by_format"]["slide16x9"]
        self.assertEqual([floors[r] for r in ("title", "section", "body", "caption")],
                         [38, 17, 11, 8.5])
        self.assertEqual(pack["severity_overrides"]["R10"], "warn")


class V6ArtworkTests(unittest.TestCase):
    def test_submission_candidate_passes(self):
        report = run_v6(v6_text())
        self.assertEqual([f.message for f in report.errors], [])
        self.assertEqual(report.exit_code(), 0)

    def test_deviations_are_reported_not_hidden(self):
        report = run_v6(v6_text())
        rules = [f.rule for f in report.warnings]
        self.assertEqual(rules.count("R10"), 4)   # four font floors
        self.assertEqual(rules.count("R12"), 5)   # five undeclared greys
        self.assertEqual(rules.count("R01w"), 1)  # baseline-only traceability
        self.assertEqual(len(report.warnings), 10)

    def test_body_word_count_matches_the_amendment(self):
        pack = linter.load_pack(PACK_V3)
        words = rb.body_word_count(
            v6_text(), pack["layout"]["body_exclude_patterns"]
        )
        self.assertEqual(words, 644)
        self.assertLessEqual(words, pack["layout"]["count_limits"]["body_words_max"])

    def test_no_open_placeholder_remains(self):
        registry = placeholder.load_registry(PLACEHOLDERS_V6)
        self.assertEqual(registry, [])

    def test_poster_number_blank_is_gone_and_abstract_id_is_kept(self):
        text = v6_text()
        self.assertNotIn("Poster No", text)
        self.assertNotIn("____", text)
        self.assertIn("Abstract ID 12", text)

    def test_release_gate_opens(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            led = Path(tmp) / "ledger.json"
            led.write_text(json.dumps(v6_ledger()), encoding="utf-8")
            code = cli.main([
                "release",
                "--text", str(support.FIXTURES / "v6_reading.txt"),
                "--ledger", str(led),
                "--rules", str(PACK_V3),
                "--layout", str(LAYOUT_V6),
                "--placeholders", str(PLACEHOLDERS_V6),
            ])
            self.assertEqual(code, 0)


class V6NegativeControls(unittest.TestCase):
    """The amendments must not have switched the checks off."""

    def test_removing_the_published_address_is_caught(self):
        text = v6_text().replace(NOTEBOOK_URL, "the author's repository")
        self.assertIn("R02", [f.rule for f in run_v6(text).errors])

    def test_removing_the_evidence_boundary_is_caught(self):
        text = v6_text().replace(
            "Evidence boundary: preliminary and self-reported, not a controlled study",
            "Evidence boundary: the pilot worked",
        )
        rules = [f.rule for f in run_v6(text).errors]
        self.assertIn("R02", rules)

    def test_removing_the_statistics_disclaimer_is_caught(self):
        text = v6_text().replace("no inferential statistics, no effect size", "clear gains")
        self.assertIn("R02b", [f.rule for f in run_v6(text).errors])

    def test_injected_effect_size_and_brand_are_caught(self):
        text = v6_text() + "\nNotes improved by 40% with ChatGPT.\n"
        rules = [f.rule for f in run_v6(text).errors]
        self.assertIn("R03", rules)
        self.assertIn("R04", rules)

    def test_injected_unapproved_citation_is_caught(self):
        text = v6_text() + "\nA recent review (Nakamura, 2024) reported the same pattern.\n"
        self.assertIn("R05", [f.rule for f in run_v6(text).errors])

    def test_the_committed_negative_control_fails_with_ten_errors(self):
        """The whole-artwork control README quotes, kept as a fixture so CI runs it."""
        report = run_v6(support.reading("v6_negative_control.txt"))
        rules = sorted(f.rule for f in report.errors)
        self.assertEqual(len(rules), 10)
        self.assertEqual(rules, ["R01", "R01", "R01", "R02", "R02", "R02b",
                                 "R03", "R03", "R03", "R04"])
        self.assertEqual(report.exit_code(), 1)


class GeometryOnlyRevisionTests(unittest.TestCase):
    """v6.1 balances the three columns. It must not change type, colour or prose."""

    LAYOUT_V61 = support.FIXTURES / "layout_16x9_v6_1.json"
    PLACEHOLDERS_V61 = support.FIXTURES / "placeholders_v6_1.json"

    def setUp(self):
        self.v6 = json.loads(LAYOUT_V6.read_text(encoding="utf-8"))
        self.v61 = json.loads(self.LAYOUT_V61.read_text(encoding="utf-8"))
        self.pack = linter.load_pack(PACK_V3)

    def run_v61(self, text: str) -> linter.Report:
        led = ledger_mod.build(
            str(support.FIXTURES / "v6_1_reading.txt"),
            [str(support.FIXTURES / "handover_memo.txt")],
        )
        ctx = rb.Context(
            text=text,
            path="v6_1.txt",
            ledger=led,
            config=self.pack,
            layout=self.v61,
            placeholders=placeholder.load_registry(self.PLACEHOLDERS_V61),
        )
        return linter.run(ctx, self.pack)

    def test_v61_passes_under_the_unchanged_pack(self):
        report = self.run_v61(support.reading("v6_1_reading.txt"))
        self.assertEqual(report.exit_code(), 0)
        self.assertEqual(len(report.errors), 0)
        self.assertEqual(len(report.warnings), 10)
        words = rb.body_word_count(
            support.reading("v6_1_reading.txt"),
            self.pack["layout"]["body_exclude_patterns"],
        )
        self.assertEqual(words, 644)

    def test_v61_release_gate_opens(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            led = Path(tmp) / "ledger.json"
            led.write_text(json.dumps(ledger_mod.build(
                str(support.FIXTURES / "v6_1_reading.txt"),
                [str(support.FIXTURES / "handover_memo.txt")],
            )), encoding="utf-8")
            code = cli.main([
                "release",
                "--text", str(support.FIXTURES / "v6_1_reading.txt"),
                "--ledger", str(led),
                "--rules", str(PACK_V3),
                "--layout", str(self.LAYOUT_V61),
                "--placeholders", str(self.PLACEHOLDERS_V61),
            ])
            self.assertEqual(code, 0)

    def test_type_and_palette_are_untouched(self):
        self.assertEqual(self.v6["font_sizes_pt"], self.v61["font_sizes_pt"])
        self.assertEqual(self.v6["colours_by_usage"], self.v61["colours_by_usage"])
        self.assertEqual(self.v6["colours"], self.v61["colours"])
        self.assertEqual(self.v6["fonts"], self.v61["fonts"])
        self.assertEqual(self.v6["page"], self.v61["page"])

    def test_only_the_document_title_differs_in_the_reading(self):
        a = support.reading("v6_reading.txt").split("\n")
        b = support.reading("v6_1_reading.txt").split("\n")
        self.assertEqual(len(a), len(b))
        diff = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
        self.assertEqual(diff, [0], "only the HTML <title> line may differ")
        self.assertIn("v6.1", b[0])

    def test_columns_are_balanced(self):
        bal = self.v61["column_balance"]
        self.assertLessEqual(bal["spread_mm"], 1.0)
        self.assertGreater(bal["v6_spread_mm"], 50.0)
        self.assertEqual(len(bal["card_bottoms_mm"]), 3)

    def test_whitespace_still_above_the_floor(self):
        floor = self.pack["layout"]["count_limits"]["whitespace_min"]
        self.assertGreaterEqual(self.v61["whitespace_ratio"], floor)


class PublishedNotebookTests(unittest.TestCase):
    """Structural checks only: the kernel run is recorded in VERIFICATION.md."""

    FILES = {
        "Module1_Text_Feature_Extraction.nb": 3,
        "Module2_LLM_vs_Human_Annotation.nb": 3,
        "Module3_Audit_Trail.nb": 4,
    }

    def test_all_three_notebooks_are_published(self):
        for name in self.FILES:
            self.assertTrue((NOTEBOOKS / name).is_file(), name)

    def test_notebooks_parse_as_notebook_files_with_input_cells(self):
        for name, inputs in self.FILES.items():
            src = (NOTEBOOKS / name).read_text(encoding="utf-8")
            self.assertIn("(*** Wolfram Notebook File ***)", src[:200], name)
            self.assertEqual(src.count('"Input"'), inputs, name)

    def test_no_cached_outputs_are_shipped(self):
        for name in self.FILES:
            src = (NOTEBOOKS / name).read_text(encoding="utf-8")
            self.assertEqual(src.count('"Output"'), 0, name)

    def test_the_corpus_is_published_and_has_the_quoted_length(self):
        excerpt = (NOTEBOOKS / "gdpr_art5_excerpt.txt").read_text(encoding="utf-8")
        self.assertEqual(len(excerpt.split()), 168)

    def test_the_closed_class_list_is_published(self):
        words = (NOTEBOOKS / "closed_class_list.txt").read_text(encoding="utf-8").split()
        self.assertGreater(len(words), 100)
        # Step 3 of Module 1 removes the modals from this list; they must be in it.
        for modal in ("shall", "must", "may"):
            self.assertIn(modal, words)

    def test_the_generator_is_deterministic(self):
        src = (NOTEBOOKS / "build_notebooks.py").read_text(encoding="utf-8")
        self.assertIn("uuid5", src)
        self.assertNotIn("uuid4()", src)

    def test_the_model_summary_is_labelled_as_author_written(self):
        src = (NOTEBOOKS / "Module2_LLM_vs_Human_Annotation.nb").read_text(encoding="utf-8")
        self.assertIn("NOT a recorded model output", src)

    def test_verification_record_names_the_kernel(self):
        src = (NOTEBOOKS / "VERIFICATION.md").read_text(encoding="utf-8")
        self.assertTrue(re.search(r"15\.0\.1", src))
        self.assertIn("24 December 2026", src)


if __name__ == "__main__":
    unittest.main()
