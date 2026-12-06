"""auditkit: a unified facade over the Evaluation Forensics tool family.

Runs each present sibling repository's own unittest suite and aggregates one
provenance-stamped report. Repositories that are not installed are reported as
``absent`` and are never counted or fabricated. Zero runtime dependencies.

Usage:
    python -m sourcebound.auditkit --root /path/to/sibling/repos [--json out.json]

Exit codes: 0 all present repos passed; 1 some repo failed; 2 bad input / nothing to audit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

FAMILY = ("veritext", "deixis-probe", "bias-lens", "evidex", "sourcebound")
LAYERS = {
    "veritext": "evidence-chain/intra-text",
    "deixis-probe": "construct-validity/probe",
    "bias-lens": "construct-validity",
    "evidex": "evidence-chain",
    "sourcebound": "provenance",
}


def discover(root):
    """Return family repos present under root (a tests/ directory marks presence)."""
    root = Path(root)
    return [r for r in FAMILY if (root / r / "tests").is_dir()]


def run_repo(repo_dir):
    """Run one repo's own suite; report real test count and pass/fail."""
    repo_dir = Path(repo_dir)
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        cwd=repo_dir, capture_output=True, text=True,
    )
    match = re.search(r"Ran (\d+) test", proc.stderr + proc.stdout)
    return {
        "repo": repo_dir.name,
        "tests": int(match.group(1)) if match else 0,
        "ok": proc.returncode == 0,
        "returncode": proc.returncode,
    }


def run_family(root, only=None):
    repos = discover(root)
    if only:
        repos = [r for r in repos if r in only]
    results = [run_repo(Path(root) / r) for r in repos]
    absent = [r for r in FAMILY if r not in repos]
    payload = {"results": results, "absent": absent}
    payload["family_sha256"] = hashlib.sha256(
        json.dumps(results, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return payload


def to_markdown(payload):
    lines = ["# auditkit family report", ""]
    for r in payload["results"]:
        state = "OK" if r["ok"] else "FAILED"
        lines.append(f"- {r['repo']} ({LAYERS.get(r['repo'], '?')}): {r['tests']} tests, {state}")
    for a in payload["absent"]:
        lines.append(f"- {a}: absent (not installed; not counted)")
    lines.append(f"- family sha256: {payload['family_sha256']}")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sourcebound.auditkit")
    ap.add_argument("--root", default=".")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    root = Path(args.root)
    if not root.is_dir():
        print("auditkit: root is not a directory", file=sys.stderr)
        return 2
    payload = run_family(root, args.only)
    print(to_markdown(payload))
    if args.json:
        Path(args.json).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    if not payload["results"]:
        return 2
    return 0 if all(r["ok"] for r in payload["results"]) else 1


if __name__ == "__main__":
    sys.exit(main())
