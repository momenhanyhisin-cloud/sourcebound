# Direction of drift: what grammaticalisation lets a linter assume, and what it forbids

Status: design note and one proposed rule (M13). No rule pack changes, no new
number. Adds a direction prior to `claim-migration` and a boundary rule that
token comparison cannot see.

Source (verified 2026-12-22): Yè Fèishēng and Xú Tōngqiāng, *Lìlùnxué Gāngyào*,
5th ed. (Peking University Press, 2025), PDF pp. 269–276 (print pp. 247–254).
The earlier version relied on a 3-page exam outline; the linguistic claims below
are now `[verified]`, the mapping to sourcebound remains `[inference]`.

## 1. Two mechanisms, one directional phenomenon

The fifth edition's section "语法演变的机制" has **two** mechanisms: **reanalysis**
(重新分析) and **analogy** (类推). Grammaticalisation is treated separately as a
common **phenomenon** (语法化：语法形式和语法范畴的产生), not a third mechanism.

Its chain is `实词 → 语法词（虚词）→ 附着成分 → 屈折词缀` (content word →
grammatical word → clitic → inflection). Left is more lexical, right more
grammatical; change runs left to right, **unidirectionality** (单向性): meaning
concrete → abstract, combination free → bound/obligatory, phonology full →
reduced/lost. The textbook notes Chinese mostly stops at function words and
rarely reaches inflectional affixes.

`docs/claim-migration.md` lists hedge loss and causal upgrade. The chain supplies
a stated expectation about which direction is common — a **prior**, not a law.

## 2. The prior, stated so it can fail

If summary and rewriting weaken in the same direction (content → function,
strong → weak), forward drift (strong assertion → hedged, sourced number →
unsourced) should be common and reverse drift (hedge → strong or causal) rarer.
Measure the ratio on pairs of an approved baseline and a derived summary; if
reverse drift is not rare, the prior fails.

- **As a severity weight** it is usable now: reverse drift is more likely an
  authored change than a compression artefact, so the same rule id can carry a
  higher severity when reversed.
- **As a decision rule** it is not usable: absence of evidence for
  degrammaticalisation is not evidence of absence, and a later, more definite
  source could explain the shift. A linter reporting "reverse drift, therefore
  wrong" would be wrong about the text and the linguistics.

## 3. Structural reanalysis and M13

The textbook defines **reanalysis** as: external form (word order, morphology)
stays the same while the construction gets a new underlying structure and
semantic interpretation — "old bottle, new wine". Its example: the string
`把 + NP + VP` stays, but *把* is reanalysed from verb to preposition and the
construction from serial-verb to adverbial-modifier. **Analogy** regularises
irregular forms toward a pattern (English *swell* → *swelled*), changing forms
not structure.

Provenance analogue (not strict reanalysis — the surface changes):

> Baseline: "On the 105-paper arXiv set, method A's recall exceeded method B's."
> Derived: "Method A's recall exceeded method B's."

A **scope** is deleted; the claim goes from conditional to unconditional.
Token comparison reports a three-word deletion but not that what is asserted
changed. **Proposed M13**: if main predicates match and the source has a
restrictor (在……上／中、对于、就……而言、当……时 / on/in/among…, for…, in the
case of…, when…, as measured by…) absent from the derived sentence, raise M13.
Fail closed if the predicate cannot be matched; quote both sentences. Severity
higher when a number is published without its population. M13 is unimplemented;
false positives include a scope legitimately supplied by surrounding text.

## 4. Not claimed

- Not claimed that the direction prior holds; the measurement comes first.
- Not claimed that 把-reanalysis and scope loss share a mechanism; they are
  analogous, which is enough for a proposal.
- Not claimed that M13 catches paraphrase ("the comparison used 105 papers; A's
  recall was higher").
- Not claimed that unidirectionality is exceptionless in all languages; it is
  the textbook's property of grammaticalisation, and a working prior.

## Connects

`docs/claim-migration.md`, `docs/discourse-provenance.md` (M7–M12), and
`docs/verification_report.md` (token comparison limit).