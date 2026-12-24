# Verification record

What was run, where, and what came back. Nothing on this page is a typed-in expectation.

## Environment

| Item | Value |
|---|---|
| Engine | Wolfram Language 15.0.1 for Linux x86 (64-bit), 2 July 2026 build |
| `$SystemID` | `Linux-x86-64` |
| Date of run | 24 December 2026 |
| Input | the three `.nb` files fetched over HTTPS from this repository's `main` branch raw URLs |

The files were not read from a working copy. Each one was downloaded from
`raw.githubusercontent.com/momenhanyhisin-cloud/sourcebound/main/notebooks/ailem2027/`,
which is the same bytes a reader gets.

## Method

For each file:

1. `URLRead[url, "Body"]` — fetch the published bytes.
2. `Hash[body, "SHA256", "HexString"]` — fingerprint what was fetched.
3. `ToExpression[body]` — parse the whole notebook as a Wolfram Language expression. A malformed `.nb` fails here.
4. `Cases[nb[[1]], Cell[BoxData[b_], "Input"] :> b]` — pull out every input cell.
5. Rebuild each cell's code from its `RowBox`, turning `\[IndentingNewLine]` back into a newline.
6. `Check[ToExpression[code], $Failed]` on each cell in order.

Step 6 is the point. A notebook that merely looks well-formed is not evidence that it runs.

## Results

| File | Bytes | Cells | Input cells | SHA-256 | Any cell failed |
|---|---|---|---|---|---|
| `Module1_Text_Feature_Extraction.nb` | 7135 | 18 | 3 | `ad356bae932c973f60f26fcb2494f4c6f43e7e1f35aa56a5620204a805cb6de5` | no |
| `Module2_LLM_vs_Human_Annotation.nb` | 7843 | 19 | 3 | `779164817ad40b8f7a9d572495ef987640c4ddaee8771dc6f16f22df18e1cc7c` | no |
| `Module3_Audit_Trail.nb` | 7708 | 15 | 4 | `525dbc8be176650323495752359c7ca2504da33b94687d3687ba23581360e202` | no |

Each SHA-256 was compared against the local file the push was made from. All three matched.

### Module 1 — returned values

```
tokens                  168
alphabeticTokens        149
lexicalCandidates        77
lexicalDensityProxy     0.458
deonticPer100Words      2.381
qualifiersPer100Words   1.786

shall 2 · must 1 · may 1
where necessary 1 · insofar as 1 · subject to 1

most frequent lexical candidates:
data 8 · personal 5 · purposes 5 · subject 3 · processed 2 · kept 2 · longer 2

closed-class experiment: withModalsClosed 0.458 -> withModalsOpen 0.482
```

### Module 2 — returned values

Run with the shipped author-written example summary, which is **not** a model output:

```
droppedByModel    shall, must, may, where necessary, insofar as, subject to
addedByModel      (none)
sourceTokens      168
summaryTokens      23
compressionRatio  0.137
```

The example drops all six markers. That is a property of the example sentence, not of any model.

### Module 3 — returned values

```
sameExcerpt      True
sameTokenCount   True
sameDensity      True
```

The record's hash, token count and density figure all agree with a fresh recomputation.

## What this does not establish

- **Not a validated measure.** The density figure is a closed-class proxy. Word-boundary matching counts strings, not senses.
- **Not a study.** No participants, no control condition, no inferential statistics, no effect size. The pilot notes behind the poster are preliminary and self-reported.
- **Not a claim about any model.** Module 2 ships an author-written example. Any statement about a model requires a response you collected and recorded.
- **Not a cross-version guarantee.** The code uses long-stable functions only, but it was executed on 15.0.1. The free Wolfram Cloud plan may run a different build and imposes computation-time limits.

## Reproduce it

In any Wolfram Language session with network access:

```wolfram
base = "https://raw.githubusercontent.com/momenhanyhisin-cloud/sourcebound/main/notebooks/ailem2027/";
src = URLRead[base <> "Module1_Text_Feature_Extraction.nb", "Body"];
Hash[src, "SHA256", "HexString"]
nb = ToExpression[src];
inputs = Cases[nb[[1]], Cell[BoxData[b_], "Input"] :> b];
codeOf[RowBox[l_]] := StringJoin[Replace[l, {"\[IndentingNewLine]" -> "\n", s_String :> s}, {1}]];
ToExpression /@ (codeOf /@ inputs);
summary
```

Or simply open the file in the free Wolfram Cloud plan and choose **Evaluation ▸ Evaluate Notebook**.
