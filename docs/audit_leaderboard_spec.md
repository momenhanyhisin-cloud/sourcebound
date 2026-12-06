# Evaluation-Audit Leaderboard — submission & audit protocol (design draft)

**Jin Xi** · design proposal [P] · NOT implemented; no leaderboard exists yet.
Companion to `docs/auditkit.md` and `deixis-probe/paper/labels_are_not_meanings.md`.

> Everything here is a design proposal. No submitted results, no rankings, no numbers are
> claimed. The point is to make "what does this benchmark actually measure" a rankable,
> auditable property instead of a footnote.

## 1 Ranking key [P]

Traditional leaderboards rank by a raw score. This one ranks by **audit completeness** first
and **construct stability S** second; the raw score is displayed but is not the sort key.
Rationale: a high score with an unaudited evidence chain is less informative than a modest
score with a fully verified one (the evidex negative result is the motivating case [F: evidex
README]).

## 2 Submission schema (required fields) [P]

- instrument: id, version, code commit, licence, dependency manifest.
- construct K: plain-language definition + what would falsify it.
- data: dataset id, SHA-256 of every split, licence, collection provenance.
- metric: name, value, uncertainty method (paired bootstrap / exact test), CI, n.
- transformation family T: each t, why it is meaning-preserving w.r.t. K, and the validation
  evidence for that claim (human judgement protocol or cited prior).
- stability: per-t flip-rate and S = 1 − max flip-rate, with CI; pre-registration timestamp
  and the pre-registered minimum S.
- negatives: abstention rules, failed transfers, and any result the authors chose not to
  report must be listed (negative-complete principle).
- provenance: link from every reported number to the code+data that regenerate it.

A submission missing any required field is accepted but marked **incomplete**, never silently
scored as complete.

## 3 Audit procedure (what a reviewer recomputes) [P]

1. Recompute the headline metric from the pinned code + data hashes; mismatch → flag.
2. Check the uncertainty method matches the claim (paired vs unpaired; bootstrap resampling
   unit = item, not token).
3. Validate T: is "meaning-preserving" actually evidenced, or assumed? Assumed → down-grade.
4. Recompute flip-rates and S; check the pre-registration predates the fit.
5. Check negatives/abstention are present; a submission with zero reported failures on a
   hard task is treated as suspicious, not as strong.
6. Assign status: **verified** (all recomputed), **partial** (some fields unverifiable),
   **unverifiable** (code/data not regenerable). Status is public and permanent.

## 4 Anti-gaming [P]

Hash-pinned data + commit-pinned code; pre-registration timestamp required for S; T families
must be diverse (a single narrow T cannot certify stability); audit status cannot be upgraded
by editing a submission — only by a new audited version.

## 5 Governance, ethics, limits [P]

Single maintainer initially, decisions logged in public issues; no personal data in
submissions; human-validation protocols for T need ethics review where annotators are
involved. Limits: the protocol inherits the validity problem of "meaning-preserving" (see
theory note §6); it is a design, and its own failure modes are untested. We state this rather
than imply the leaderboard is built or validated.
