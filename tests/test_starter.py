"""Starter-pack tests: the neutral pack works on a non-poster document.

The fixtures here are synthetic (see fixtures/starter/README.md); they exist
to prove the tool is not hard-wired to the AILEM poster.
"""

import json
import unittest

import support
from sourcebound import cli, ledger as ledger_mod, linter, placeholder
from sourcebound import rules_builtin as rb

STARTER = support.ROOT / "fixtures" / "starter"
PACK = support.ROOT / "rules" / "starter.json"


def starter_ledger() -> dict:
    return ledger_mod.build(
        str(STARTER / "baseline.txt"), [str(STARTER / "constraints.txt")]
    )


def run(text: str) -> linter.Report:
    pack = linter.load_pack(PACK)
    ctx = rb.Context(
        text=text,
        path="starter.txt",
        ledger=starter_ledger(),
        config=pack,
        placeholders=placeholder.load_registry(STARTER / "placeholders.json"),
    )
    return linter.run(ctx, pack)


class StarterPackTests(unittest.TestCase):
    def test_pack_loads_and_declares_only_implemented_rules(self):
        pack = linter.load_pack(PACK)
        self.assertEqual(pack["name"], "starter/document")
        self.assertNotIn("R09", pack["rules"])

    def test_baseline_passes_without_a_layout_spec(self):
        report = run((STARTER / "baseline.txt").read_text(encoding="utf-8"))
        self.assertEqual([f.message for f in report.errors], [])
        self.assertEqual(report.exit_code(), 0)

    def test_frozen_sentence_is_shared_with_the_constraints(self):
        data = starter_ledger()
        shared = [c for c in data["claims"] if c["also_in"]]
        self.assertTrue(shared, "the frozen wording appears in both documents")

    def test_injected_self_praise_is_caught(self):
        text = (STARTER / "baseline.txt").read_text(encoding="utf-8")
        report = run(text + "\nThis groundbreaking pilot is award-winning.\n")
        rules = [f.rule for f in report.errors]
        self.assertIn("R08", rules)

    def test_injected_proof_wording_is_caught(self):
        text = (STARTER / "baseline.txt").read_text(encoding="utf-8")
        report = run(text + "\nThe count proved that evening hours work.\n")
        rules = [f.rule for f in report.errors]
        self.assertIn("R03", rules)

    def test_injected_citation_is_caught(self):
        text = (STARTER / "baseline.txt").read_text(encoding="utf-8")
        report = run(text + "\nEarlier work (Nguyen, 2021) said the same.\n")
        self.assertIn("R05", [f.rule for f in report.errors])

    def test_unbound_sentence_is_caught(self):
        text = (STARTER / "baseline.txt").read_text(encoding="utf-8")
        report = run(text + "\nAttendance doubled after the new schedule began.\n")
        self.assertIn("R01", [f.rule for f in report.errors])

    def test_release_blocks_on_the_declared_gap(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            led = Path(tmp) / "ledger.json"
            led.write_text(json.dumps(starter_ledger()), encoding="utf-8")
            code = cli.main([
                "release",
                "--text", str(STARTER / "baseline.txt"),
                "--ledger", str(led),
                "--rules", str(PACK),
                "--placeholders", str(STARTER / "placeholders.json"),
            ])
            self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
