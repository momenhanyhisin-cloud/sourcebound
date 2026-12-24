# AILEM 2027 teaching notebooks

Three Wolfram Notebooks to go with the poster *Transparent AI in the LSP Classroom* (Abstract ID 12, AILEM closing conference, Osijek, 13–14 May 2027).

Author: Jin Xi, Zhengzhou University. Contact: panditchirag296@gmail.com. Licence: MIT.

## What is here

| File | What it does |
|---|---|
| `Module1_Text_Feature_Extraction.nb` | Counts a lexical density proxy, deontic modals and qualification phrases in a short legal text. Plots the counts. Shows how one edit to the closed-class list moves the density figure. |
| `Module2_LLM_vs_Human_Annotation.nb` | Compares a model summary with your own annotation of the same source. Lists the markers the summary dropped and the compression ratio. Makes no model call. |
| `Module3_Audit_Trail.nb` | Builds a shareable record of one run: source citation, SHA-256 of the excerpt, parameters, engine version, outputs and the limits of the claim. Exports JSON. |
| `gdpr_art5_excerpt.txt` | The 168-token source text used by all three notebooks. |
| `closed_class_list.txt` | The function-word list used by the density proxy. |
| `lesson_plan_90min.md` | A 90-minute class built on the three notebooks. |
| `build_notebooks.py` | Regenerates the three `.nb` files. Kept so you can see how they were made. |
| `VERIFICATION.md` | What was run, on which engine, and the values that came back. |

The excerpt is embedded in each notebook. Nothing downloads at run time and no API key is needed.

## How to run

1. Download the `.nb` file.
2. Open it in the free Wolfram Cloud plan (a browser and a free account are enough), or on a desktop licence.
3. Choose **Evaluation ▸ Evaluate Notebook**.

The notebooks ship with **no cached outputs**. You produce the numbers yourself. That is deliberate: a template whose outputs you cannot regenerate is not a template.

**What each option can do.** Wolfram Player is free and reads and prints notebooks, but it does not run computations, so it will not evaluate these cells ([Wolfram documentation](https://reference.wolfram.com/language/tutorial/NotebooksAsDocuments.html)). The free Wolfram Cloud plan does evaluate and edit in the browser, with computation-time and storage limits ([Wolfram licensing notes](https://www.wolfram.com/notebooks/licensing-options.html)). A desktop licence has neither limit. No institutional purchase is needed for the classroom use described here.

## Expected results

Run Module 1 on the shipped excerpt and you should get:

| Quantity | Value |
|---|---|
| Tokens (whitespace split) | 168 |
| Alphabetic tokens | 149 |
| Lexical candidates | 77 |
| Lexical density proxy | 0.458 |
| Deontic markers per 100 words | 2.381 |
| Qualification phrases per 100 words | 1.786 |
| `shall` / `must` / `may` | 2 / 1 / 1 |
| `where necessary` / `insofar as` / `subject to` | 1 / 1 / 1 |

Delete `shall`, `must` and `may` from the closed-class list and the proxy rises from 0.458 to 0.482. Step 3 of Module 1 does this for you.

**Verification.** Every input cell of all three notebooks was parsed and evaluated in Wolfram Language 15.0.1 (Linux x86-64) on 24 December 2026, reading the files back from this repository's raw URLs. The values above are that run's output, not typed-in expectations. See `VERIFICATION.md`.

## Source of the text

Regulation (EU) 2016/679 (GDPR), Article 5(1)(a), (d), (e) and Article 5(2). EUR-Lex CELEX 02016R0679. Text taken from [gdpr-info.eu/art-5-gdpr](https://gdpr-info.eu/art-5-gdpr/), accessed 24 December 2026. The excerpt keeps the wording and drops the numbering; the four principle names in brackets are kept because they are part of the article.

## Two things to keep straight

**The example summary in Module 2 is not a model output.** It is a sentence the author wrote to show the mechanics. Replace it with a response you collected, and record the model, version, prompt and date in Module 3.

**These are teaching proxies, not measurements.** Word-boundary matching counts strings, not senses. The density figure depends on a closed-class list that a reader can change. The pilot notes behind the poster are preliminary and self-reported, not a controlled study. There are no inferential statistics and no effect size.

## Cite

Jin Xi. *AILEM 2027 teaching notebooks: transparent text analysis for the LSP classroom.* Version 0.2.2, sourcebound, 2026, github.com/momenhanyhisin-cloud/sourcebound.
