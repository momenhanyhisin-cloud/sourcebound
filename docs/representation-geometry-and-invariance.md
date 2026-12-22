# Representation geometry and invariance: what a numbering does not mean

Source: Robert Ghrist, *The Mathematics of Machine Intelligence* (Chinese translation, 2026-12-22), ch. 6–9, 18–21, 35, 38. PDF page numbers.

## Three geometric facts

1. **Dot products are length × angle.** `u·v = ||u|| ||v|| cos θ` (p. 50). Centring vectors changes their cosine similarities (p. 52). Any report of "similarity" must state whether vectors were centred and whether they were length-normalised.
2. **High-dimensional random directions are nearly orthogonal.** Two independent random directions in `R^d` have cosine with standard deviation about `1/sqrt(d)` (pp. 60–65, 258, 261). In `R^1000`, at least nine of ten random pairs have angle within about six degrees of 90° (p. 258). A near-zero cosine is therefore the default, not evidence of meaningful independence.
3. **Matrix rank fixes what can be seen.** For an `m × n` matrix, `rank + nullity = n` (p. 127). A 100×784 layer has at most 100 visible directions and at least 684 blind directions. SVD writes any matrix as rotate–stretch–rotate, and the best rank-`k` approximation drops the smallest singular values; the squared Frobenius error equals the sum of their squares (pp. 142–148).

## Invariance: the part that matters for sourcebound

The book's chapter 38 classifies architectures by which connections are **zero** and which weights are **equal** (pp. 285–290):

- convolution: far-away edges are zero, weights shared across positions, equivariant to translation;
- recurrent net: all but previous state and new input are zero, weights shared over time;
- graph net: non-neighbours are zero, one shared `W`, equivariant to node renumbering;
- transformer: attention weights are computed from data, equivariant to token renumbering until positional information is added.

sourcebound already makes the analogous distinction for a document: changing a layout reflows words but must not retype them; a different slide is a permutation of the same claims, not a different claim set. Re-numbering an identifier, a section, or a slide is a permutation, not new content.

## Proposed use in sourcebound (A74, documentation only)

- When comparing two layouts or two numbering schemes, distinguish **renaming** (permutation) from **content change**. A rule may require the same claim set remain visible under a permutation, but must not treat the numeric label itself as evidence.
- A one-hot or identifier vector carries no similarity; do not use cosine between IDs to argue two claims are related (ch. 8, pp. 54–59).
- A high-dimensional embedding whose cosine is near zero may simply be almost orthogonal by default; do not upgrade "near zero" to "independent" without a null baseline (p. 258).
- This is a design rationale, not an executable lint rule. No rule ID is added.
