import unittest

import support  # noqa: F401  (sets sys.path)
from sourcebound import textutil


class NormalisationTests(unittest.TestCase):
    def test_smart_quotes_and_dashes_fold(self):
        self.assertEqual(textutil.normalize("author’s"), "author's")
        self.assertEqual(textutil.normalize("a—b"), "a-b")
        self.assertEqual(textutil.normalize("a–b"), "a-b")

    def test_column_padding_collapses(self):
        wide = "alpha" + " " * 40 + "beta"
        self.assertEqual(textutil.normalize(wide), "alpha beta")

    def test_hyphenated_linebreak_is_rejoined(self):
        self.assertEqual(textutil.dehyphenate("code-\nswitching"), "code-switching")
        # Tokens are identical whether the hyphen sat at a line break or mid-line.
        self.assertEqual(textutil.tokens("code-\nswitching indices"), textutil.tokens("code-switching indices"))

    def test_em_dash_at_line_end_is_punctuation_not_syllabification(self):
        # The poster has '... study —\nno inferential statistics ...'
        self.assertEqual(textutil.flow("study —\nno"), "study - no")

    def test_flow_joins_lines(self):
        self.assertEqual(textutil.flow("one\ntwo  three"), "one two three")


class OrderedContainsTests(unittest.TestCase):
    def test_exact_sequence_found(self):
        self.assertTrue(textutil.ordered_contains("a b c d", "b c"))

    def test_interleaved_column_noise_tolerated(self):
        hay = "Illustrative snippet - full notebook shared as downloadable Fig. 3 template."
        self.assertTrue(textutil.ordered_contains(hay, "Illustrative snippet - full notebook shared as downloadable template", max_gap=6))

    def test_paraphrase_rejected(self):
        self.assertFalse(textutil.ordered_contains("the model improved results", "the model significantly improved results"))

    def test_gap_budget_enforced(self):
        hay = "alpha " + " ".join(f"x{i}" for i in range(30)) + " beta"
        self.assertFalse(textutil.ordered_contains(hay, "alpha beta", max_gap=10))
        self.assertTrue(textutil.ordered_contains(hay, "alpha beta", max_gap=40))


if __name__ == "__main__":
    unittest.main()