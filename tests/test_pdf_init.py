"""PDF-backed ledger tests (skipped when pymupdf is absent).

`init --baseline some.pdf` must build claims from the column-aware reading
order, and each span must re-read to the claim text through the same extractor.
"""

import unittest

import support

try:
    import pymupdf  # type: ignore

    HAVE_PYMUPDF = True
except ImportError:  # pragma: no cover
    HAVE_PYMUPDF = False


@unittest.skipUnless(HAVE_PYMUPDF, "pymupdf not installed")
class PdfBaselineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = support.TempCopy()
        self.pdf = self.tmp.dir / "baseline.pdf"
        doc = pymupdf.open()
        page = doc.new_page(width=595, height=842)
        y = 72
        for line in support.reading("a0_reading.txt").split("\n"):
            line = line.strip()
            if not line:
                continue
            page.insert_text((50, y), line[:110].encode("latin-1", "replace").decode("latin-1"), fontsize=9)
            y += 14
            if y > 800:
                page = doc.new_page(width=595, height=842)
                y = 72
        doc.save(self.pdf)
        doc.close()

    def tearDown(self):
        self.tmp.cleanup()

    def test_init_from_pdf_builds_claims(self):
        from sourcebound import ledger as ledger_mod

        data = ledger_mod.build(str(self.pdf), [])
        self.assertGreater(len(data["claims"]), 30)
        self.assertTrue(all(c["status"] == "verified" for c in data["claims"]))

    def test_spans_reread_through_the_extractor(self):
        from sourcebound import dual, ledger as ledger_mod, textutil

        data = ledger_mod.build(str(self.pdf), [])
        norm = textutil.normalize(dual.extract(self.pdf))
        for claim in data["claims"][:15]:
            span = claim["source_span"]
            self.assertEqual(norm[span["start"] : span["end"]], claim["text"])

    def test_ledger_check_rechecks_pdf_spans(self):
        from sourcebound import ledger as ledger_mod

        data = ledger_mod.build(str(self.pdf), [])
        result = ledger_mod.check_spans(data)
        self.assertTrue(result["ok"], result["issues"][:3])
        self.assertGreater(result["checked"], 30)

    def test_cli_init_accepts_a_pdf(self):
        from sourcebound import cli

        out = self.tmp.dir / "ledger.json"
        code = cli.main([
            "init", "--baseline", str(self.pdf), "--out", str(out),
        ])
        self.assertEqual(code, 0)
        self.assertTrue(out.exists())

    def test_unreadable_baseline_is_exit_two(self):
        from sourcebound import cli

        bad = self.tmp.dir / "broken.pdf"
        bad.write_bytes(b"this is not a pdf")
        code = cli.main([
            "init", "--baseline", str(bad), "--out", str(self.tmp.dir / "l.json"),
        ])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
