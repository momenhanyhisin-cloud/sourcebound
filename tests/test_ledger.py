import json
import unittest

import support
from sourcebound import ledger


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.data = support.ledger_data()

    def test_claims_are_verified_with_spans(self):
        claims = self.data["claims"]
        self.assertGreater(len(claims), 50)
        for claim in claims:
            self.assertEqual(claim["status"], "verified")
            self.assertTrue(claim["source_span"]["file"].endswith("a0_reading.txt"))
            self.assertGreater(claim["source_span"]["end"], claim["source_span"]["start"])

    def test_span_really_points_at_the_text(self):
        baseline = (support.FIXTURES / "a0_reading.txt").read_text(encoding="utf-8")
        for claim in self.data["claims"][:10]:
            span = claim["source_span"]
            start, end = span["start"], span["end"]
            # Spans are recorded in the normalised coordinate space.
            from sourcebound import textutil

            self.assertEqual(textutil.normalize(baseline)[start:end], claim["text"])

    def test_source_coverage_is_recorded(self):
        memo_hits = [c for c in self.data["claims"] if c["also_in"]]
        self.assertTrue(memo_hits, "at least the title and the conference facts come from the memo")

    def test_bad_status_is_rejected(self):
        broken = json.loads(json.dumps(self.data))
        broken["claims"][0]["status"] = "probably-true"
        with self.assertRaises(ValueError):
            ledger.validate(broken)

    def test_sentence_mapping_returns_ids(self):
        ids = ledger.map_sentence("LSP students increasingly rely on commercial large language models for text analysis.", self.data)
        self.assertTrue(ids)


if __name__ == "__main__":
    unittest.main()