"""Tests for the auditkit family facade (real subprocess runs on tiny fake repos)."""

import json
import tempfile
import unittest
from pathlib import Path

from sourcebound import auditkit


def make_repo(root, name, ok=True):
    d = Path(root) / name / "tests"
    d.mkdir(parents=True, exist_ok=True)
    (d / "test_x.py").write_text(
        "import unittest\n"
        "class T(unittest.TestCase):\n"
        "    def test_a(self):\n"
        f"        self.assertTrue({ 'True' if ok else 'False' })\n",
        encoding="utf-8",
    )
    return d


class TestDiscover(unittest.TestCase):
    def test_present_only(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, "veritext")
            make_repo(root, "bias-lens")
            self.assertEqual(auditkit.discover(root), ["veritext", "bias-lens"])

    def test_absent_root(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(auditkit.discover(root), [])


class TestRun(unittest.TestCase):
    def test_ok_count(self):
        with tempfile.TemporaryDirectory() as root:
            d = make_repo(root, "veritext", ok=True)
            r = auditkit.run_repo(d.parent)
            self.assertEqual(r["tests"], 1)
            self.assertTrue(r["ok"])

    def test_fail(self):
        with tempfile.TemporaryDirectory() as root:
            d = make_repo(root, "veritext", ok=False)
            r = auditkit.run_repo(d.parent)
            self.assertFalse(r["ok"])
            self.assertNotEqual(r["returncode"], 0)


class TestAggregate(unittest.TestCase):
    def test_entries_and_absent(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, "veritext")
            p = auditkit.run_family(root)
            self.assertEqual(len(p["results"]), 1)
            self.assertIn("evidex", p["absent"])
            self.assertTrue(p["family_sha256"])

    def test_hash_changes_with_result(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, "veritext", ok=True)
            h1 = auditkit.run_family(root)["family_sha256"]
            make_repo(root, "veritext", ok=False)
            h2 = auditkit.run_family(root)["family_sha256"]
            self.assertNotEqual(h1, h2)

    def test_markdown_reports_absent(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, "veritext")
            md = auditkit.to_markdown(auditkit.run_family(root))
            self.assertIn("absent", md)
            self.assertIn("not counted", md)


class TestCli(unittest.TestCase):
    def test_exit0(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, "veritext", ok=True)
            self.assertEqual(auditkit.main(["--root", root]), 0)

    def test_exit1(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, "veritext", ok=False)
            self.assertEqual(auditkit.main(["--root", root]), 1)

    def test_exit2_baddir(self):
        self.assertEqual(auditkit.main(["--root", "/no/such/dir/xyz"]), 2)

    def test_exit2_empty(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(auditkit.main(["--root", root]), 2)

    def test_json_writes(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, "veritext")
            out = Path(root) / "report.json"
            auditkit.main(["--root", root, "--json", str(out)])
            self.assertTrue(out.exists())
            self.assertIn("results", json.loads(out.read_text()))

    def test_only_filters(self):
        with tempfile.TemporaryDirectory() as root:
            make_repo(root, "veritext")
            make_repo(root, "bias-lens")
            p = auditkit.run_family(root, only=["veritext"])
            self.assertEqual([r["repo"] for r in p["results"]], ["veritext"])


if __name__ == "__main__":
    unittest.main()
