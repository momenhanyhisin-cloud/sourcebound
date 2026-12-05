"""Shared test helpers. Imports the package from src/ without installation."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

FIXTURES = ROOT / "fixtures" / "ailem2027"
PACK = ROOT / "rules" / "ailem2027.json"


def reading(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def pack() -> dict:
    return json.loads(PACK.read_text(encoding="utf-8"))


_LEDGER: dict | None = None


def ledger_data() -> dict:
    """Build the ledger from the fixtures, once per test process.

    The ledger is derived data: committing it would let it drift away from the
    baseline it was built from, which is the exact failure this tool exists to
    prevent.
    """
    global _LEDGER
    if _LEDGER is None:
        from sourcebound import ledger as ledger_mod

        _LEDGER = ledger_mod.build(
            str(FIXTURES / "a0_reading.txt"),
            [str(FIXTURES / "handover_memo.txt")],
        )
    return _LEDGER


class TempCopy:
    """A scratch copy of one fixture text, so a test can mutate it freely."""

    def __init__(self, name: str = "16x9_reading.txt"):
        self.dir = Path(tempfile.mkdtemp(prefix="sb-test-"))
        self.path = self.dir / name
        shutil.copy(FIXTURES / name, self.path)

    @property
    def text(self) -> str:
        return self.path.read_text(encoding="utf-8")

    def write(self, text: str) -> str:
        self.path.write_text(text, encoding="utf-8")
        return str(self.path)

    def replace(self, old: str, new: str) -> str:
        text = self.text
        assert old in text, f"fixture does not contain {old!r}"
        return self.write(text.replace(old, new, 1))

    def append(self, extra: str) -> str:
        return self.write(self.text + "\n" + extra + "\n")

    def cleanup(self) -> None:
        shutil.rmtree(self.dir, ignore_errors=True)