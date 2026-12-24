# A 90-minute class: making the black box visible

Built on the three notebooks in this folder. Written for undergraduate sociolinguistics, ESP and discipline-text courses. Group size 12–30, pairs or threes.

**What students need.** A browser and a free Wolfram Cloud account. Nothing to install and no institutional licence. If the room has no network, run the notebooks before class and hand out the printed outputs; the discussion still works, but say plainly that the class is then reading results rather than producing them.

**What students should be able to do afterwards.** Name one decision that a text-analysis number depends on. Show what a fluent summary dropped. Hand in a record that lets someone else check their figure.

---

## 0–15 min · Teacher demonstrates

Open Module 1. Evaluate it in front of the class. Read out three numbers: 168 tokens, 77 lexical candidates, proxy 0.458.

Then ask the question that drives the lesson: *what has to be true for 0.458 to mean anything?*

Run Step 3. The proxy moves to 0.482 because three modals changed sides. Nothing about the text changed. Only a list did.

Say the point out loud: the number is a consequence of a decision, and the decision is ours to defend.

## 15–40 min · Groups run Module 2

Each group opens Module 2 and evaluates it. The shipped `llmSummary` is the author's example, not a model output. Tell them that before they start.

Two options, depending on your setting:

- **With a chatbot available.** Each group asks a model to summarise the GDPR excerpt in two sentences. They paste the response into `llmSummary`, note the model name, version, prompt and date, and re-evaluate.
- **Without one.** Groups use the shipped example and treat it as a text to audit. The exercise still teaches the comparison; it just does not license any claim about a model.

Task: find every marker the summary dropped. For each one, write a sentence beginning *"A reader of the summary would now believe…"*.

The interesting cases are `where necessary` and `insofar as`. The first turns a conditional duty into a flat one. The second removes the exception that limits storage. Fluent prose hides both losses well.

## 40–65 min · Groups discuss model bias

Bring the class back together. Put three categories on the board — the same three as Table 2 on the poster:

| Category | Question to ask |
|---|---|
| Over-simplification | Which variation disappeared, and does the reader know it was there? |
| Social meaning | Whose register or stance got flattened, and who is mis-attributed? |
| Unstated bias | What did the summary leave implicit that a reader will take as neutral? |

Each group places one of its findings in a category and defends the placement. Disagreement between groups is the useful part; do not resolve it quickly.

Close with the line the poster ends on: the learner, not the model, decides what counts as evidence.

## 65–90 min · Share notebooks, write reflections

Groups open Module 3 and evaluate it. They export the JSON record and swap it with another group.

The receiving group checks three things: does the excerpt hash match, does the token count match, does the density figure match. If a group changed the closed-class list, the record should say so.

Each student writes a short reflection: one decision they made, one thing they could not check, one thing they would do differently.

Collect the notebooks and the records. The record is the assessable artefact; the reflection tells you whether the student understood why it matters.

---

## Assessment

Mark the record, not the prose. Three checks:

1. **Traceability.** Can someone else reproduce the number from what is written down? Source, hash, parameters, code.
2. **Honesty about limits.** Does the student say what the proxy cannot do? A student who writes "this is not a validated count" has understood the lesson.
3. **A defended decision.** Can the student explain one choice — closed-class list, marker set, tokeniser — and what changes if they choose otherwise?

## Adapting to discipline texts

Replace `legalText` with a paragraph of medical or engineering prose. Keep the closed-class list fixed across the texts you compare, and record every change.

Suggested features to look at, matching the poster's Table 2:

- **Medical.** Evidential verbs (*indicates*, *suggests*), hedging (*consistent with*, *likely*), and how often a claim is attributed to a source.
- **Engineering.** Agentless passive, nominalisation rate, tolerance language (*approximately*, *tolerances*).

The marker lists in Module 1 are a starting point, not a standard. Ask students to justify any list they add to.

## What this class does not do

It does not measure a model's accuracy. It does not compare models. It produces no inferential statistics and no effect size. The pilot behind the poster came from the author's own study group and was not controlled. Treat everything here as a teaching exercise and as preliminary observation.
