import json
import unittest
from pathlib import Path

import support
from sourcebound import cli, ledger


def result_checked(data):
    return ledger.check_spans(data)["checked"]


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

    def test_all_issue_kinds_are_reported(self):
        data = json.loads(json.dumps(self.ledger))
        claims = data["claims"]
        claims[0]["source_span"] = None
        claims[1]["source_span"]["start"] = -1
        claims[2]["source_span"]["start"] = "not-an-int"
        claims[3]["source_span"]["line"] = 99999
        claims[4]["source_span"]["line"] = "not-an-int"
        claims[5]["source_span"] = "not-an-object"
        claims[6]["source_span"]["file"] = str(self.tmp.dir)
        result = ledger.check_spans(data)
        kinds = {i["kind"] for i in result["issues"]}
        self.assertIn("missing_span", kinds)
        self.assertIn("out_of_range", kinds)
        self.assertIn("bad_span", kinds)
        self.assertIn("line_mismatch", kinds)
        self.assertIn("unreadable_file", kinds)
        bad_line = [i for i in result["issues"]
                    if i["id"] == claims[4]["id"] and i["kind"] == "bad_span"]
        self.assertTrue(bad_line)

    def test_cli_json_output_and_bad_input(self):
        path = self.tmp.dir / "ledger.json"
        path.write_text(json.dumps(self.ledger), encoding="utf-8")
        report = self.tmp.dir / "check.json"
        code = cli.main(["ledger", "check", "--ledger", str(path),
                         "--json", str(report)])
        self.assertEqual(code, 0)
        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["checked"], result_checked(self.ledger))
        broken = self.tmp.dir / "broken.json"
        broken.write_text("{not json", encoding="utf-8")
        self.assertEqual(cli.main(["ledger", "check", "--ledger", str(broken)]), 2)

    def test_cli_exit_zero_then_one(self):
        path = self.tmp.dir / "ledger.json"
        path.write_text(json.dumps(self.ledger), encoding="utf-8")
        self.assertEqual(cli.main(["ledger", "check", "--ledger", str(path)]), 0)
        self.tmp.replace("Teaching the Future", "Teaching the Past")
        self.assertEqual(cli.main(["ledger", "check", "--ledger", str(path)]), 1)


if __name__ == "__main__":
    unittest.main()
