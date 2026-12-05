# Starter fixtures (SYNTHETIC — not real research)

Unlike `fixtures/ailem2027/`, everything in this folder is **made up for the tests**. The "branch library pilot" does not exist. The folder demonstrates the smallest possible sourcebound setup for a new project:

| File | Role |
|---|---|
| `baseline.txt` | The approved document. `init` builds the ledger from it. |
| `constraints.txt` | The project's prohibitions in prose. A human transcribes them into a rule pack. |
| `placeholders.json` | One declared gap (the schedule), blocking. |
| `../../rules/starter.json` | The minimal pack: unbound sentences, proof wording, new citations, self-praise, evasion requests, undeclared placeholders. No layout rules. |

Try it:

```bash
export PYTHONPATH=src
python3 -m sourcebound init --baseline fixtures/starter/baseline.txt \
    --source fixtures/starter/constraints.txt --out /tmp/starter_ledger.json
python3 -m sourcebound lint --text fixtures/starter/baseline.txt \
    --ledger /tmp/starter_ledger.json --rules rules/starter.json \
    --placeholders fixtures/starter/placeholders.json
```

To adopt sourcebound for your own project: copy `rules/starter.json`, rename it, and replace every parameter block with your project's own prohibitions. Do not keep the demo defaults and assume they protect you — a pack only checks what it declares.
