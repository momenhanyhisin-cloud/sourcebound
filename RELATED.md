# Related work, and what is actually different

Checked on 2026-12-05 by reading the pages linked below. Where a check failed, the entry says **not verified** rather than guessing a version number. No star counts, download counts or benchmarks are quoted anywhere in this file, because a number that moves is a number that will be wrong.

## Citation and claim verification

| Project | What it verifies | Licence | Where |
|---|---|---|---|
| **VeriQuote** | The answering model must attach a verbatim quote to every claim. A deterministic matcher confirms the quote exists in the source (exact, typography-normalised, elided, then fuzzy by character-trigram Dice); a temperature-0 judge scores entailment. Score = the lower of the two. | MIT | `github.com/rickintoplace/veriquote`, `CITATION.cff` states version 0.4.x, released 2026-10-08; npm page dated 2026-09-29 |
| **sourcecheck** | Locates each quoted passage in the supplied source texts (exact → normalised → fuzzy), returns offsets, grades claims supported / partial / unsupported / uncited, and reports coverage for the whole output. | not verified | npm `sourcecheck`, page dated 2026-09-20; zero-dependency TypeScript |
| **cite-sight** | Claim-evidence review across a paper's bibliography: verdicts supported / partially supported / contradicted / insufficient / unavailable, each quote checked for exact occurrence with offsets computed locally. | not verified | `raw.githubusercontent.com/michael-borck/cite-sight/HEAD/docs/privacy-and-claim-checking.md` |
| **claimcheck** (several projects share the name) | One variant executes a claim against code and proves the check *could* have failed (verdicts PROVEN / CONTRADICTED / NO-TEETH / NOT-LOCATED / NOT-CHECKABLE). Another is a CI commenter for pull requests. | not verified | npm `@mattmuller/claimcheck` (2026-11-04); npm `claimcheck-cli` with a GitHub Action |
| **glassbox** | Matches a sentence the agent said ("all 76 tests pass") to the tool result behind it; verdicts contradicted / unverified / stale. | not verified | `raw.githubusercontent.com/aldohushi1-stack/glassbox/HEAD/docs/CLAIMS.md` |
| **CiteGuard** | Grounds citations against U.S. case law on CourtListener, marks fabrications deterministically, hands the rest to a human, signs an audit certificate. | commercial | `veriprajna.com/demos/legal-ai-citation-verification` |

## Provenance and standards

| Project | What it does | State as of 2026-12-05 |
|---|---|---|
| **C2PA Content Credentials** | Cryptographically signed manifests recording how an asset was produced and modified. Proves process history, not truth. | Technical Specification 2.4 (April 2026), with a crJSON serialisation and a `c2pa.ai-disclosure` assertion; *Content Credentials Deployment Guidance* published July 2026 (`c2pa.org/a-new-implementation-guide-for-content-credentials/`, dated 2026-07-31) |
| **Agent Skills** | A skill is a folder with `SKILL.md`: YAML frontmatter where `name` (≤64 chars, lowercase and hyphens, matching the directory) and `description` (≤1024 chars) are required, plus progressive disclosure of supporting files. | `agentskills.io/specification` |

## What sourcebound does that the table above does not

The comparison that matters is not "does it check citations" — four of the entries above do that well, and better than this project does. The comparison is **what is being checked against**.

- Those tools take *sources* as input and ask whether a claim is supported by them. sourcebound also takes a **negative list** as input: sentences the deliverable is forbidden to contain, words that must not appear, links that must not exist yet, a palette it must not leave, a font floor it must not go under. The prohibition is data with its own schema, and violating it fails the build. None of the projects above models a prohibition at all; their rules are about evidence, not about restraint.
- C2PA answers "who touched this file and when". sourcebound answers "does this sentence have a place in the source it claims to come from, and does it say something the project forbids". They are compatible: a C2PA manifest could wrap a sourcebound receipt.
- The **placeholder contract** — a gap with an owner question and a `blocking` flag that keeps `release` at exit code 1, and that distinguishes an open gap from a marker someone quietly deleted — has no counterpart in any entry above.
- **Dual-layout token identity** (same words, different arrangement, compared as a multiset after repairing line-break hyphenation) is specific to artefacts that exist in more than one format. `sourcecheck` compares a claim to a source; nothing above compares two renderings of the same content to each other.

Three further differences are engineering, not conceptual, and are stated so they are not mistaken for novelty: column-aware PDF reading order (needed because `pdftotext -layout` interleaves poster columns), whole-word sequence matching with a gap budget (needed because a caption can split a sentence), and a `measure` step that lifts page size, font histogram, colour usage and whitespace out of the rendered PDF so the layout rules check the artefact instead of a stale JSON description of it.

## Withdrawn claims

- **poster-design**: the design brief listed it as a comparator for layout. Not verified here: no documentation page was read, so no claim is made about what it does beyond "it is a poster editor". It is removed from the originality argument.
- **"first" / "only"**: not used anywhere. The negative-list capability was not found in the six projects above, which is evidence, not proof, that nobody else has built it; wording is kept to what was checked.

## How this file is maintained

An entry stays only if the link resolved and the stated facts were read from it. Anything else is marked *not verified* and is excluded from the argument. When a project changes, the date at the top of this file changes too.