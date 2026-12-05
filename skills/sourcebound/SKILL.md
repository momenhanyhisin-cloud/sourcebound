---
name: sourcebound
description: Check a document, poster or slide deck against its source materials and its own prohibition list before delivery. Use when a deliverable must not contain banned wording, invented citations, brand names, unsourced sentences, live placeholder links or unapproved layout values, or when two layout versions of the same content must be proven to carry identical words.
license: MIT
compatibility: Requires Python 3.10+. PDF reading and measuring need pymupdf.
metadata:
  version: "0.2.0"
  repository: https://github.com/momenhanyhisin-cloud/sourcebound
---

# sourcebound

Compile source materials into a deliverable, then prove the deliverable did not drift from them.

## When to use this skill

Use it when the user is about to send something consequential — a conference poster, an abstract, a grant page, a slide deck — and there is a written list of things it must not say or must not contain.

Do not use it for general proofreading, style advice, or translation. It does not improve prose; it refuses to let prose exceed its evidence.

## Workflow

1. **Build the ledger** from the approved baseline (the version the user already signed off), with every constraint document as an extra source:

   ```bash
   python3 -m sourcebound init --baseline approved.txt --source memo.txt --out ledger.json
   ```

2. **Lint the candidate** against the project's rule pack. Never invent a pack: its parameters must be transcribed from the user's own prohibitions, and every rule the user states but the pack cannot express must be reported as unchecked.

   ```bash
   python3 -m sourcebound lint --text candidate.txt --ledger ledger.json \
       --rules rules/<project>.json --layout layout.json --placeholders placeholders.json \
       --json report.json --md report.md
   ```

3. **Read the exit code.** 0 = pass, 1 = violation or blocking gap, 2 = bad input. A warning is not a pass: repeat the warnings to the user with their numbers.

4. **Check the second layout** if the content exists twice:

   ```bash
   python3 -m sourcebound verify --left a0.pdf --right slide.pdf --geometry
   ```

5. **Measure the artifact** instead of trusting the spec:

   ```bash
   python3 -m sourcebound measure --pdf poster.pdf --format A0 --out layout.json
   ```

6. **Gate the release** and produce the receipt:

   ```bash
   python3 -m sourcebound release --text candidate.txt --ledger ledger.json \
       --rules rules/<project>.json --layout layout.json --placeholders placeholders.json
   python3 -m sourcebound receipt --ledger ledger.json --lint-report report.json --out receipt.html
   ```

## Rules of conduct

- Report findings verbatim, with rule ids and counts. Never "fix" a violation by rewording the user's content unless asked.
- Never resolve a placeholder by guessing a URL, a poster number or a missing statistic. A blocking gap stays blocking.
- If a finding looks like a false positive, say so and show the evidence; do not silently lower a threshold. Severity changes belong in the pack, with a written reason.
- Do not claim a check ran unless it did. R16 and R17 are process conventions and are never reported as machine-checked.
- Refuse requests to rewrite text in order to defeat plagiarism or AI-detection systems.

## Files this skill reads

- `<project>.json` rule pack — the user's prohibitions as data: banned patterns, brands, anchors, term variants, palette, font floors, count limits.
- `ledger.json` — claims with `source_ref` and `source_span`.
- `layout.json` — page geometry, fonts by role, colours, figures, decor.
- `placeholders.json` — gaps with an owner question and a `blocking` flag.

## Output contract

Report in this order: exit code, error count and rule ids, warning count with the exact numbers they carry, blocking placeholders, then what remains unverified. Keep it short. The receipt HTML is the artifact to hand over, not a summary of it.