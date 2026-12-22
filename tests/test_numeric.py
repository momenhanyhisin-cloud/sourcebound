import json
import tempfile
import unittest
from pathlib import Path

import support
from sourcebound import cli, numeric

TEXT = "In 2026 the 7B model uses about 84 GB in BF16; 2 seeds are reported."


def claim(cid="N1", quote="about 84 GB", **overrides):
    base = {
        "id": cid,
        "quote": quote,
        "value": "84 GB",
        "domain_unit": "bytes per model, BF16 params+grads+FP32 moments",
        "discretization": "n/a (formula estimate)",
        "solver_tolerance": "n/a",
        "mode_version": "BF16 mixed precision",
        "uncertainty": "none reported",
        "premises": "excludes activations and workspace",
    }
    base.update(overrides)
    return base


def records(*claims, allow=None):
    return {"claims": list(claims), "allow_unclaimed": allow or []}


class NumericTests(unittest.TestCase):
    def test_complete_record_passes(self):
        rep = numeric.audit(TEXT, records(claim()))
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["items"][0]["status"], "ok")

    def test_blank_field_is_reported_by_code(self):
        rep = numeric.audit(TEXT, records(claim(mode_version="")))
        self.assertFalse(rep["ok"])
        self.assertIn("P-N4", rep["items"][0]["missing_fields"])
        self.assertEqual(rep["issues"][0]["kind"], "missing_fields")

    def test_quote_must_occur_in_text(self):
        rep = numeric.audit(TEXT, records(claim(quote="about 99 GB")))
        self.assertFalse(rep["ok"])
        self.assertFalse(rep["items"][0]["quote_found"])
        self.assertEqual(rep["issues"][0]["kind"], "quote_not_found")

    def test_strict_lists_unclaimed_numbers_and_honours_allow(self):
        rep = numeric.audit(TEXT, records(claim()), strict=True)
        self.assertIn("2026", rep["unclaimed_numbers"])
        self.assertIn("2", rep["unclaimed_numbers"])
        rep2 = numeric.audit(
            TEXT, records(claim(), allow=["2026", "2 seeds"]), strict=True
        )
        self.assertNotIn("2026", rep2["unclaimed_numbers"])
        self.assertNotIn("2", rep2["unclaimed_numbers"])

    def test_duplicate_id_is_rejected(self):
        with self.assertRaises(ValueError):
            numeric.audit(TEXT, records(claim(), claim()))

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td) / "text.txt"
            rp = Path(td) / "records.json"
            tp.write_text(TEXT, encoding="utf-8")
            rp.write_text(json.dumps(records(claim())), encoding="utf-8")
            self.assertEqual(cli.main(["numeric", "--text", str(tp), "--records", str(rp)]), 0)
            rp.write_text(json.dumps(records(claim(premises=""))), encoding="utf-8")
            self.assertEqual(cli.main(["numeric", "--text", str(tp), "--records", str(rp)]), 1)
            rp.write_text("{not json", encoding="utf-8")
            self.assertEqual(cli.main(["numeric", "--text", str(tp), "--records", str(rp)]), 2)


if __name__ == "__main__":
    unittest.main()
