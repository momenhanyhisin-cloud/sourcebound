import unittest

import support
from sourcebound import dual, placeholder


class DualLayoutTests(unittest.TestCase):
    def test_identical_texts(self):
        text = support.reading("16x9_reading.txt")
        self.assertTrue(dual.compare_texts(text, text).identical)

    def test_reflow_across_lines_is_not_a_difference(self):
        a = "code-switching indices on short corpora"
        b = "code-\nswitching indices on short\ncorpora"
        self.assertTrue(dual.compare_texts(a, b).identical)

    def test_one_word_change_is_caught(self):
        left = support.reading("16x9_reading.txt")
        right = left.replace("Social meaning may be over-simplified", "Social meaning is over-simplified")
        diff = dual.compare_texts(left, right)
        self.assertFalse(diff.identical)
        self.assertIn("may", diff.missing)
        self.assertIn("is", diff.extra)

    def test_duplicated_word_is_caught(self):
        left = "the learner decides"
        right = "the learner decides decides"
        diff = dual.compare_texts(left, right)
        self.assertEqual(diff.extra, {"decides": 1})

    def test_missing_file_is_an_input_error(self):
        with self.assertRaises(dual.InputError):
            dual.extract("does-not-exist.pdf")


class PlaceholderTests(unittest.TestCase):
    def test_scan_finds_markers(self):
        found = placeholder.scan("Poster No. ____\nQR placeholder\n[to be confirmed]")
        self.assertEqual(len(found), 3)

    def test_real_artwork_declares_every_marker(self):
        registry = placeholder.load_registry(support.FIXTURES / "placeholders.json")
        text = support.reading("16x9_reading.txt")
        unresolved = placeholder.unresolved(registry, text)
        self.assertTrue(unresolved, "the artwork still carries open gaps")

    def test_gate_blocks_on_blocking_placeholder(self):
        registry = [
            {"id": "p1", "marker": "QR placeholder", "owner_question": "link", "blocking": True},
        ]
        allowed, blockers = placeholder.release_gate(registry, "QR placeholder")
        self.assertFalse(allowed)
        self.assertEqual(len(blockers), 1)

    def test_deleted_marker_is_worse_than_open(self):
        registry = [
            {"id": "p1", "marker": "QR placeholder", "owner_question": "link", "blocking": True},
        ]
        _, blockers = placeholder.release_gate(registry, "no marker here")
        self.assertEqual(blockers[0]["state"], "marker_missing")

    def test_resolved_placeholder_does_not_block(self):
        registry = [
            {"id": "p1", "marker": "QR placeholder", "owner_question": "link", "blocking": True, "resolved": True},
        ]
        allowed, _ = placeholder.release_gate(registry, "")
        self.assertTrue(allowed)

    def test_non_blocking_gap_allows_release(self):
        registry = [
            {"id": "p1", "marker": "____", "owner_question": "poster number", "blocking": False},
        ]
        allowed, _ = placeholder.release_gate(registry, "Poster No. ____")
        self.assertTrue(allowed)


if __name__ == "__main__":
    unittest.main()