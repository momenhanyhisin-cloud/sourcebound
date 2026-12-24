#!/usr/bin/env python3
"""Generate the three AILEM 2027 teaching notebooks (.nb) plus corpus and lesson plan.

Every Input cell is written as a plain code line, so the file can be re-parsed and
re-evaluated in a real Wolfram kernel. No Output cells are cached: the reader runs
Evaluation > Evaluate Notebook and gets the numbers themselves.
"""
import pathlib, uuid

OUT = pathlib.Path(__file__).resolve().parent

CORPUS = (
    "Personal data shall be: processed lawfully, fairly and in a transparent manner in relation to the data subject "
    "('lawfulness, fairness and transparency'); accurate and, where necessary, kept up to date; every reasonable step must be taken "
    "to ensure that personal data that are inaccurate, having regard to the purposes for which they are processed, are erased or "
    "rectified without delay ('accuracy'); kept in a form which permits identification of data subjects for no longer than is necessary "
    "for the purposes for which the personal data are processed; personal data may be stored for longer periods insofar as the personal "
    "data will be processed solely for archiving purposes in the public interest, scientific or historical research purposes or statistical "
    "purposes in accordance with Article 89(1) subject to implementation of the appropriate technical and organisational measures required "
    "by this Regulation in order to safeguard the rights and freedoms of the data subject ('storage limitation'); The controller shall be "
    "responsible for, and be able to demonstrate compliance with, paragraph 1 ('accountability')."
)

CLOSED = ("a an the and or but nor of in on at to for from by with as is are was were be been being am do does did have has had "
          "will would shall should can could may might must not no that this these those which who whom whose what when where while "
          "if than then so such it its they them their he she his her we us our you your i me my there here all any both each few "
          "more most other some only own same too very just also into over under again further once about against between during "
          "before after above below up down out off through within without upon across per via")

SOURCE_NOTE = (
    "Source of the excerpt: Regulation (EU) 2016/679 (GDPR), Article 5(1)(a), (d), (e) and Article 5(2). "
    "EUR-Lex CELEX 02016R0679. Text taken from gdpr-info.eu/art-5-gdpr/, accessed 24 December 2026. "
    "The excerpt is embedded below so the notebook runs with no network access."
)

# ---------------------------------------------------------------- notebook I/O
def wl_str(s: str) -> str:
    """Escape a Python string into a Wolfram Language string literal."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def code_cell(lines):
    parts = []
    for i, ln in enumerate(lines):
        if i:
            parts.append('"\\[IndentingNewLine]"')
        parts.append(wl_str(ln))
    return "Cell[BoxData[RowBox[{" + ", ".join(parts) + '}]], "Input"]'


def text_cell(s, style="Text"):
    return "Cell[" + wl_str(s) + ', "' + style + '"]'


def write_nb(name, cells):
    body = ",\n".join(cells)
    nb = (
        "(* Content-type: application/vnd.wolfram.mathematica *)\n\n"
        "(*** Wolfram Notebook File ***)\n(* http://www.wolfram.com/nb *)\n\n"
        "(* Created for the AILEM 2027 closing conference poster, Abstract ID 12. *)\n"
        "(* Licence: MIT. No cached outputs: run Evaluation > Evaluate Notebook. *)\n\n"
        "Notebook[{\n" + body + "\n},\n"
        'WindowSize -> {1100, 850},\nWindowMargins -> {{Automatic, Automatic}, {Automatic, Automatic}},\n'
        'StyleDefinitions -> "Default.nb",\nFrontEndVersion -> "15.0 for Linux x86 (64-bit)",\n'
        'ExpressionUUID -> "' + str(uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/momenhanyhisin-cloud/sourcebound/notebooks/ailem2027/" + name)) + '",\n'
        'TaggingRules -> <|"Author" -> "Jin Xi", "Project" -> "AILEM 2027", "Module" -> "' + name + '"|>\n]\n'
    )
    p = OUT / name
    p.write_text(nb, encoding="utf-8")
    return p


# --------------------------------------------------------------- shared cells
def corpus_cells():
    return [
        text_cell(SOURCE_NOTE),
        code_cell([
            "legalText = " + wl_str(CORPUS) + ";",
            "",
            "(* Closed-class list. Function words only. Edit it and the proxy moves: that is the point. *)",
            "closedClass = StringSplit[" + wl_str(CLOSED) + "];",
            "",
            "tokens = StringSplit[legalText, Whitespace];",
            'alphaTokens = Select[tokens, StringMatchQ[#, RegularExpression["^[A-Za-z][A-Za-z\'-]*$"]] &];',
            "lexicalCandidates = Select[alphaTokens, ! MemberQ[closedClass, ToLowerCase[#]] &];",
            "",
            'countMarker[s_] := Length[StringCases[legalText, RegularExpression["(?i)\\\\b" <> s <> "\\\\b"]]];',
            'deonticMarkers = {"shall", "must", "may"};',
            'qualifierPhrases = {"where necessary", "insofar as", "subject to"};',
            "deontic = Association[# -> countMarker[#] & /@ deonticMarkers];",
            "qualifiers = Association[# -> countMarker[#] & /@ qualifierPhrases];",
            "",
            "summary = Association[",
            '  "tokens" -> Length[tokens],',
            '  "alphabeticTokens" -> Length[alphaTokens],',
            '  "lexicalCandidates" -> Length[lexicalCandidates],',
            '  "lexicalDensityProxy" -> Round[N[Length[lexicalCandidates]/Length[tokens]], 0.001],',
            '  "deonticPer100Words" -> Round[N[100 Total[Values[deontic]]/Length[tokens]], 0.001],',
            '  "qualifiersPer100Words" -> Round[N[100 Total[Values[qualifiers]]/Length[tokens]], 0.001]',
            "];",
        ]),
    ]


# ------------------------------------------------------------------- Module 1
m1 = [
    text_cell("Module 1 - Text Feature Extraction", "Title"),
    text_cell("AILEM 2027 closing conference, Osijek, 13-14 May 2027. Poster to accompany Abstract ID 12. Author: Jin Xi, Zhengzhou University."),
    text_cell("What this does", "Section"),
    text_cell("It counts three things in a short legal text: a lexical density proxy, deontic modals, and qualification phrases. "
              "Every number comes from a rule you can read and change. Nothing here is a part-of-speech tagger, and the density figure is a teaching proxy, not a validated measure."),
    text_cell("How to run it", "Section"),
    text_cell("Open the file in the free Wolfram Cloud plan, then choose Evaluation > Evaluate Notebook. "
              "Wolfram Player opens the file but does not evaluate new input. A desktop licence also works. "
              "The excerpt is embedded, so no download or API key is needed."),
    text_cell("Step 1 - load the text and count", "Section"),
] + corpus_cells() + [
    text_cell("Step 2 - read the numbers", "Section"),
    code_cell([
        "Dataset[summary]",
        "BarChart[Values[Join[deontic, qualifiers]],",
        "  ChartLabels -> Placed[Keys[Join[deontic, qualifiers]], Below, Rotate[#, 0] &],",
        '  ChartStyle -> {Orange, Blue, Blue, Gray, Gray, Gray},',
        '  AxesLabel -> {None, "count"}, ImageSize -> 520,',
        '  PlotLabel -> "Deontic modals and qualification phrases, GDPR Art. 5 excerpt"]',
        "TakeLargest[Counts[ToLowerCase /@ lexicalCandidates], 10]",
    ]),
    text_cell("Step 3 - change one thing and watch it move", "Section"),
    text_cell("Remove \"shall\" from closedClass and re-evaluate. The density proxy rises, because a modal is now counted as content. "
              "That single edit is the lesson: the number depends on a decision, and the decision belongs to the reader, not to the software."),
    code_cell([
        'closedClassShort = DeleteCases[closedClass, "shall" | "must" | "may"];',
        "lexicalShort = Select[alphaTokens, ! MemberQ[closedClassShort, ToLowerCase[#]] &];",
        'Association["withModalsClosed" -> Round[N[Length[lexicalCandidates]/Length[tokens]], 0.001],',
        '  "withModalsOpen" -> Round[N[Length[lexicalShort]/Length[tokens]], 0.001]]',
    ]),
    text_cell("Swap in your own text", "Section"),
    text_cell("Set legalText to a paragraph of medical or engineering prose and re-evaluate. "
              "Keep the closed-class list fixed while you compare texts, and record every change in Module 3."),
    text_cell("Boundary", "Section"),
    text_cell("Word-boundary matching counts strings, not senses. \"may\" as a month and \"may\" as permission are the same hit here. "
              "Treat the output as a prompt for close reading, not as evidence about the text."),
]

# ------------------------------------------------------------------- Module 2
m2 = [
    text_cell("Module 2 - LLM Summary against Human Annotation", "Title"),
    text_cell("AILEM 2027 closing conference. Companion to Module 1. Author: Jin Xi."),
    text_cell("What this does", "Section"),
    text_cell("It puts a model summary next to your own annotation of the same source and lists what the summary dropped. "
              "The notebook makes no model call. You paste the summary you collected, so the comparison stays reproducible and no API key is needed."),
    text_cell("Read this before you use the example", "Section"),
    text_cell("The llmSummary below was written by the author to show the mechanics. It is not a recorded model output. "
              "Replace it with a real response and record the model name, version, prompt and date in Module 3."),
    text_cell("Step 1 - load the same source text", "Section"),
] + corpus_cells() + [
    text_cell("Step 2 - paste the summary and your annotation", "Section"),
    code_cell([
        "(* Author-written example, NOT a recorded model output. Replace with your own. *)",
        'llmSummary = "Personal data has to be processed lawfully and transparently, kept accurate, and stored no longer than needed. '
        'The controller is accountable for compliance.";',
        "",
        "(* Your own reading of the source. These are the counts Module 1 produces. *)",
        "manualAnnotation = Join[deontic, qualifiers];",
        "",
        'countIn[text_, s_] := Length[StringCases[text, RegularExpression["(?i)\\\\b" <> s <> "\\\\b"]]];',
        "markers = Keys[manualAnnotation];",
        "comparison = Table[",
        '  <|"marker" -> m, "inSource" -> countIn[legalText, m],',
        '    "studentCount" -> manualAnnotation[m], "inSummary" -> countIn[llmSummary, m]|>,',
        "  {m, markers}];",
        "Dataset[comparison]",
    ]),
    text_cell("Step 3 - the divergence report", "Section"),
    code_cell([
        'dropped = Select[comparison, #inSource > 0 && #inSummary == 0 &];',
        'added = Select[comparison, #inSource == 0 && #inSummary > 0 &];',
        'Association["droppedByModel" -> dropped[[All, "marker"]],',
        '  "addedByModel" -> added[[All, "marker"]],',
        '  "sourceTokens" -> Length[tokens],',
        '  "summaryTokens" -> Length[StringSplit[llmSummary, Whitespace]],',
        '  "compressionRatio" -> Round[N[Length[StringSplit[llmSummary, Whitespace]]/Length[tokens]], 0.001]]',
    ]),
    text_cell("What to write down", "Section"),
    text_cell("For each dropped marker, ask what the reader loses. Dropping \"where necessary\" turns a conditional duty into a flat one. "
              "Dropping \"insofar as\" removes the exception that limits storage. A fluent summary can be wrong in exactly this way, and the count makes the loss visible."),
    text_cell("Coding rubric", "Section"),
    text_cell("Three categories, matching Table 2 on the poster: over-simplification, social meaning, unstated bias. "
              "Name the category, quote the words, and say what a reader would now believe. The rubric names categories to look for; it does not report observed pilot counts."),
    text_cell("Boundary", "Section"),
    text_cell("One summary of one paragraph is an exercise, not a study. Do not report a difference here as a model property. "
              "Preliminary and self-reported, not a controlled study."),
]

# ------------------------------------------------------------------- Module 3
m3 = [
    text_cell("Module 3 - Audit Trail", "Title"),
    text_cell("AILEM 2027 closing conference. Companion to Modules 1 and 2. Author: Jin Xi."),
    text_cell("What this does", "Section"),
    text_cell("It builds a shareable record of one run: the source and its hash, the parameters, the code that ran, the numbers that came out, and the limits of the claim. "
              "The record is generated from the run, so it cannot drift from the output."),
    text_cell("Step 1 - reproduce the run", "Section"),
] + corpus_cells() + [
    text_cell("Step 2 - build the record", "Section"),
    code_cell([
        "auditRecord = Association[",
        '  "recordId" -> "ailem2027-art5-demo",',
        '  "createdUTC" -> DateString[Now, "ISODateTime", TimeZone -> 0],',
        '  "engine" -> $Version,',
        '  "source" -> Association[',
        '    "citation" -> "Regulation (EU) 2016/679, Article 5(1)(a),(d),(e) and 5(2)",',
        '    "celex" -> "02016R0679",',
        '    "retrievedFrom" -> "https://gdpr-info.eu/art-5-gdpr/",',
        '    "accessed" -> "2026-12-24"],',
        '  "input" -> Association[',
        '    "tokens" -> Length[tokens],',
        '    "sha256OfExcerpt" -> Hash[legalText, "SHA256", "HexString"]],',
        '  "parameters" -> Association[',
        '    "tokenizer" -> "StringSplit[text, Whitespace]",',
        '    "closedClassSize" -> Length[closedClass],',
        '    "deonticMarkers" -> deonticMarkers,',
        '    "qualifierPhrases" -> qualifierPhrases,',
        '    "matching" -> "case-insensitive regular expression with word boundaries"],',
        '  "outputs" -> Association["summary" -> summary, "deontic" -> deontic, "qualifiers" -> qualifiers],',
        '  "boundary" -> "Teaching proxy. Not a validated part-of-speech count. Preliminary and self-reported, not a controlled study."',
        "];",
        "Dataset[auditRecord]",
    ]),
    text_cell("Step 3 - export and share", "Section"),
    code_cell([
        'json = ExportString[auditRecord, "JSON"];',
        "Short[json, 12]",
        '(* Uncomment to save locally, then attach the file to your submission or repository. *)',
        '(* Export["audit_record.json", auditRecord, "JSON"]; *)',
    ]),
    text_cell("Step 4 - check the record against a rerun", "Section"),
    code_cell([
        'Association["sameExcerpt" -> Hash[legalText, "SHA256", "HexString"] === auditRecord["input", "sha256OfExcerpt"],',
        '  "sameTokenCount" -> Length[tokens] === auditRecord["input", "tokens"],',
        '  "sameDensity" -> summary["lexicalDensityProxy"] === auditRecord["outputs", "summary", "lexicalDensityProxy"]]',
    ]),
    text_cell("Why this matters", "Section"),
    text_cell("A commercial chatbot gives you an answer. It does not give you the source hash, the closed-class list, or the matching rule, "
              "so a classmate cannot check your figure and a teacher cannot mark your reasoning. This record is the difference."),
]

for nm, cells in [("Module1_Text_Feature_Extraction.nb", m1),
                  ("Module2_LLM_vs_Human_Annotation.nb", m2),
                  ("Module3_Audit_Trail.nb", m3)]:
    p = write_nb(nm, cells)
    print(p.name, p.stat().st_size, "bytes")

(OUT / "gdpr_art5_excerpt.txt").write_text(CORPUS + "\n", encoding="utf-8")
(OUT / "closed_class_list.txt").write_text(CLOSED + "\n", encoding="utf-8")
print("corpus tokens:", len(CORPUS.split()))
