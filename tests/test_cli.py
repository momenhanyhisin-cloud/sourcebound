import json
import unittest
from pathlib import Path

import support
from sourcebound import cli


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = support.TempCopy()

    def tearDown(self):
        self.tmp.cleanup()

    def ledger_path(self):
        path = self.tmp.dir / "ledger.json"
        if not path.exists():
            support.ledger_data()
            from sourcebound import ledger as ledger_mod

            path.write_text(__import__("json").dumps(support.ledger_data()), encoding="utf-8")
        return path

    def base_args(self, text=None):
        return [
            "--text", text or str(self.tmp.path),
            "--ledger", str(self.ledger_path()),
            "--rules", str(support.PACK),
            "--layout", str(support.FIXTURES / "layout_16x9.json"),
            "--placeholders", str(support.FIXTURES / "placeholders.json"),
        ]

    def test_lint_exit_zero_on_clean_artwork(self):
        self.assertEqual(cli.main(["lint", *self.base_args()]), 0)

    def test_lint_exit_one_on_violation(self):
        path = self.tmp.append("This is significant and award-winning.")
        self.assertEqual(cli.main(["lint", *self.base_args(path)]), 1)

    def test_release_blocks_while_gaps_are_open(self):
        self.assertEqual(cli.main(["release", *self.base_args()]), 1)

    def test_missing_rule_pack_is_an_input_error(self):
        args = self.base_args()
        args[args.index("--rules") + 1] = "nope.json"
        self.assertEqual(cli.main(["lint", *args]), 2)

    def test_missing_text_is_an_input_error(self):
        args = self.base_args()
        args[args.index("--text") + 1] = "nope.txt"
        self.assertEqual(cli.main(["lint", *args]), 2)

    def test_pack_declaring_an_unknown_rule_is_an_input_error(self):
        bad = json.loads(support.PACK.read_text())
        bad["rules"] = ["R01", "R99"]
        path = self.tmp.dir / "bad_pack.json"
        path.write_text(json.dumps(bad), encoding="utf-8")
        args = self.base_args()
        args[args.index("--rules") + 1] = str(path)
        self.assertEqual(cli.main(["lint", *args]), 2)

    def test_init_writes_a_ledger(self):
        out = self.tmp.dir / "ledger.json"
        code = cli.main([
            "init",
            "--baseline", str(support.FIXTURES / "a0_reading.txt"),
            "--source", str(support.FIXTURES / "handover_memo.txt"),
            "--out", str(out),
        ])
        self.assertEqual(code, 0)
        data = json.loads(out.read_text())
        self.assertTrue(data["claims"])

    def test_verify_identical_and_tampered(self):
        left = support.FIXTURES / "a0_reading.txt"
        self.assertEqual(cli.main(["verify", "--left", str(left), "--right", str(self.tmp.path)]), 0)
        tampered = self.tmp.append("An extra sentence that is not in the other version.")
        self.assertEqual(cli.main(["verify", "--left", str(left), "--right", tampered]), 1)

    def test_lint_writes_json_and_markdown(self):
        js = self.tmp.dir / "r.json"
        md = self.tmp.dir / "r.md"
        cli.main(["lint", *self.base_args(), "--json", str(js), "--md", str(md)])
        self.assertTrue(json.loads(js.read_text())["passed"])
        self.assertIn("Result: PASS", md.read_text())

    def test_receipt_is_written(self):
        js = self.tmp.dir / "r.json"
        cli.main(["lint", *self.base_args(), "--json", str(js)])
        out = self.tmp.dir / "receipt.html"
        code = cli.main([
            "receipt",
            "--ledger", str(self.ledger_path()),
            "--lint-report", str(js),
            "--placeholders", str(support.FIXTURES / "placeholders.json"),
            "--text", str(self.tmp.path),
            "--artifact", str(self.tmp.path),
            "--out", str(out),
        ])
        self.assertEqual(code, 0)
        html = out.read_text()
        self.assertIn("Provenance receipt", html)
        self.assertIn("AI-use disclosure", html)


if __name__ == "__main__":
    unittest.main()