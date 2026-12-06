# Contributing

## Before anything else

A rule that no test fires is a rule this repository may not claim. If you add a prohibition to a pack, add the implementation, the parameter block, and one test that injects the violation and asserts the rule id appears in the errors.

## Running the checks

```bash
export PYTHONPATH=src
python3 -m unittest discover -s tests -t tests        # 93 tests, ~3 s
python3 -m sourcebound init --baseline fixtures/ailem2027/a0_reading.txt \
    --source fixtures/ailem2027/handover_memo.txt --out /tmp/ledger.json
python3 -m sourcebound lint --text fixtures/ailem2027/a0_reading.txt \
    --ledger /tmp/ledger.json --rules rules/ailem2027.json \
    --layout fixtures/ailem2027/layout_a0.json \
    --placeholders fixtures/ailem2027/placeholders.json
```

The bundled artifacts must stay at **0 errors**. Warnings are allowed and are expected to be explained: a new warning needs a sentence in `SELFCHECK.md` saying what it is.

## Rules of the house

1. **Two kinds of test, both required.** A true negative on the real artwork (no false finding) and a true positive on an injected violation (no missed finding). A test that only exercises a helper function does not count as coverage for a rule.
2. **No threshold tuning to make a build green.** If the artwork really violates a rule, the finding stays and the severity change goes into `severity_overrides` with a written reason. A pack that hides its own findings is worse than no pack.
3. **Never invent a value.** A missing link, poster number or statistic becomes a placeholder with an owner question, never a plausible guess.
4. **Comments explain why.** The code says what it does. A comment is for the reason a reader would otherwise question — why the hyphen repair keeps a hyphen, why the gap budget exists.
5. **No runtime dependencies.** Standard library only. `pymupdf` stays optional and behind `ImportError`.
6. **English in code, comments and commit subjects.** Deliberate: the fixtures are bilingual, the tool is not.

## Commit messages

Imperative subject, under 72 characters, then a body explaining the defect that motivated the change. Mention the rule id when the change touches a rule.

## Scope

Pull requests that add a rule whose parameters cannot be expressed in `schemas/rules.schema.json` should extend the schema first, in the same commit. Pull requests that make the tool "helpfully" rewrite the user's text will be closed: R18 exists because that is the wrong job.
