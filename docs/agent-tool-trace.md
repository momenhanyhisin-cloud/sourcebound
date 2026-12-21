# From action sentence to observed span: agent traces, parameter checks and multi-turn drift

Status: design note. One proposed reporting field and two candidate ledger
checks; no rule pack is changed.

Source: MIT 6.S191 *Introduction to Deep Learning* (2026 course notes, Chinese
handout, 156 pp.; page numbers are PDF pages). `[transcribed]` marks claims
taken from the handout; the mapping to sourcebound is `[inference]`.

## 1. The problem in one example

The handout walks through a toy agent with five tools: current time, weather,
send-email, create-calendar-event, delete-file (K283-K284, p.94). Asked to
create an event "next Thursday at 2:32 p.m.", the model fills in a date that
is not next Thursday; asked to send mail, it picks a recipient from the
user's mailbox; every action tool returns only a success string.
`[transcribed]`

Two lessons follow directly for provenance:

1. A sentence saying an action was performed is not evidence that it was.
   The verifiable object is the **trace**: an ordered list of spans, each
   carrying tool name, arguments, return value and time (K283, p.89).
2. The error in the example lives in a *parameter*, not in the final prose.
   Any check that reads only the answer text would miss it (K284, p.94).

## 2. Where this touches the existing design

sourcebound's proposed agent provenance (R-A1–R-A5) already separates tool
observations from model claims and requires that claims an action happened
be backed by a non-completion record. This note adds three concrete pieces
from the handout.

### 2.1 Proposal A-T1: a tool span record

Each action line in the ledger points to a span record:

```
span_id, turn, tool, arguments, return, observed_at
```

Rules that follow from the handout's failure cases `[inference]`:

- A claim of the form "sent / created / deleted" must point to a span whose
  tool matches the verb and whose return is not an error.
- If the tool only returns a mock string (the handout's email and calendar
  tools do), the return value cannot support a claim that a real-world state
  changed; mark the status `placeholder` under the existing placeholder
  contract rather than `verified`.
- Argument values that come from the user (dates, recipients) are
  checked against the user's turn. The model's paraphrase is not the source.

### 2.2 Proposal A-T2: system prompt is not an enforcement boundary

The handout's practical advice for agents is to constrain dangerous actions
with permissions or human confirmation, not with a system-prompt sentence,
because the prompt is one message among many competing constraints
(K283-K284, p.94). `[transcribed]`

sourcebound analogue: a rule pack can *report* that a deliverable violates a
prohibition, but passing the linter is not the same as the action being safe.
In the tool ledger this means an action allow-list or a "requires
confirmation" flag is a separate control from any claim in the text; write
both, and do not let a passing text check stand in for the control.

### 2.3 Proposal A-T3: turn index on every span, and drift as a reported quantity

The handout reports that safety behaviour can degrade over a long normal
conversation and defines drift as `Δ = S(1) − S(T)` for a safety score `S`
measured at turn 1 and turn `T` (K282, p.91). `[transcribed]`

For sourcebound, the provenance analogue is not a safety score but an
**anchor distance**: how far a claim at turn `T` sits from the source text
it originally cited, once the conversation has gone on. We do not propose to
compute `S(T)` here. We propose only that `turn` (and session identifier) is
recorded on every span and ledger claim, so that a later audit can slice by
turn instead of pooling the whole conversation.

## 3. Out-of-distribution inputs and uncertainty

The handout describes the same problem in scientific emulators (K287, p.105):
an emulator is trained to imitate a simulator; it inherits the simulator's
systematic error, gives no guarantee off the training distribution, and has
no iterative residual signal at inference. Its recommended practice is to
report uncertainty, monitor whether inputs fall inside the training
distribution, and return to the simulator or experiment for consequential
decisions. `[transcribed]`

Mapping `[inference]`: any generated deliverable that passes through a model
should record (a) the model or tool identity, (b) whether the input was in
the model's domain, (c) an uncertainty marker if available. These are
provenance fields, not truth guarantees; they tell a reviewer when to go back
to the primary source.

## 4. Reporting template

| Field | Why | Existing hook |
|---|---|---|
| `span_id`, `tool`, `arguments`, `return` | verify action claims against observation | agent provenance R-A1–R-A5 |
| `turn`, `session_id` | detect degradation over a trajectory | new |
| `status` (`verified` / `placeholder` / `inferred`) | mock returns cannot be `verified` | claim ledger statuses |
| `in_domain` | flag extrapolation | new |
| confirmation flag for dangerous actions | separate control from text | placeholder contract style |

## 5. What this note is not

- It does not implement a trace collector and adds no rule identifier.
- It does not claim that a recorded trace is complete; a tool may have side
  effects not captured by its return string.
- It does not evaluate any live agent; the handout's agent is a teaching
  demonstration.

## References

- MIT 6.S191 (2026), *Introduction to Deep Learning*, Chinese handout, 156 pp.
  `[transcribed]`
- Internal: `K245–K291` knowledge log; `docs/agent-provenance.md`;
  `docs/discourse-provenance.md`; `docs/coherence-and-reconciliation.md`.
