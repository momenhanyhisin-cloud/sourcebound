import json
import unittest
from pathlib import Path

import support
from sourcebound import cli, ledger


class LedgerCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = support.TempCopy("a0_reading.txt")
        self.ledger = ledger.build(str(self.tmp.path), [str(support.FIXTURES / "handover_memo.txt")])

    def tearDown(self):
        self.tmp.cleanup()

    def test_clean_ledger_resolves(self):
        result = ledger.check_spans(self.ledger)
        self.assertTrue(result["ok"], result["issues"][:3])
        self.assertEqual(result["issues"], [])
        self.assertGreater(result["checked"], 50)

    def test_edited_source_is_flagged(self):
        self.tmp.replace("Teaching the Future", "Teaching the Past")
        result = ledger.check_spans(self.ledger)
        self.assertFalse(result["ok"])
        self.assertTrue(any(i["kind"] == "text_mismatch" for i in result["issues"]))

    def test_missing_source_file_is_flagged(self):
        self.tmp.path.unlink()
        result = ledger.check_spans(self.ledger)
        self.assertFalse(result["ok"])
        self.assertTrue(any(i["kind"] == "missing_file" for i in result["issues"]))

    def test_relative_paths_resolve_against_root(self):
        rel = json.loads(json.dumps(self.ledger))
        for claim in rel["claims"]:
            claim["source_span"]["file"] = Path(claim["source_span"]["file"]).name
        result = ledger.check_spans(rel, root=self.tmp.dir)
        self.assertTrue(result["ok"], result["issues"][:3])

    def test_cli_exit_zero_then_one(self):
        path = self.tmp.dir / "ledger.json"
        path.write_text(json.dumps(self.ledger), encoding="utf-8")
        self.assertEqual(cli.main(["ledger", "check", "--ledger", str(path)]), 0)
        self.tmp.replace("Teaching the Future", "Teaching the Past")
        self.assertEqual(cli.main(["ledger", "check", "--ledger", str(path)]), 1)


if __name__ == "__main__":
    unittest.main()
