# 5. The publication pipeline: from research draft to submissible paper

## Why

The workflow of docs 01–04 produces a paper that grows alongside the research: every result is written down as
it arrives, every number is registered, and the main/supplementary division is loose because the priority is
completeness, not economy. That is the right way to write during research, and it produces a document that is
too long, too dense, and unevenly clear for submission. The publication pipeline is the sequence of passes that
turns it into a submissible paper. Each pass is a separate iteration with the human in the loop, and each has a
prompt pack in `templates/prompts/`.

## The sequence

```
research draft          Stage 1           Stage 2            Stage 3           Stage 4
(everything written, ──> COMPRESSION ────> CLARITY ────────> TRIAGE ─────────> REVIEW
 main/SI division       to journal         rewriting          sections to      independent
 loose)                 format             (+10% margin)      SI               reading
```

The order is not arbitrary:

1. **Compression before clarity.** Clarifying prose is effort spent per word; compressing first means the effort
   is not spent on text that will later be cut or moved. Compression also reveals the skeleton of the paper —
   what the story actually is — which every later pass depends on.
2. **Clarity before triage.** Deciding which sections deserve main-text space requires judging what they
   contribute, and that judgement is impossible while the text is hard to parse. Once every section reads
   clearly, its cost-benefit is visible.
3. **Triage before review.** An independent review of structure is only meaningful when the structure is final.
   Reviewing earlier produces comments on text that later moves, and erodes trust in the review process itself.

## The invariants

These hold across every stage. They are what keep four passes of agent-assisted editing from degrading the paper
instead of improving it.

- **Numbers are frozen.** No pass may alter a number or detach it from the caveat or criterion the text attaches
  to it. All edits are structural and expository. New numbers require registration in `claims.toml` before they
  enter the text (doc 01).
- **Nothing is deleted, only moved.** Content that leaves the main text goes to the supplementary information
  with its references intact. Deletion is a human decision made explicitly, never a side effect of compression.
- **Human text is authoritative.** Approved passages are never rewritten in a later pass. Ratified decisions are
  registered so that no future session reintroduces what was deliberately removed (the handoff file,
  `templates/clarity_handoff.md`).
- **Word budgets are hard constraints.** Every pass that rewrites prose carries an explicit budget. Without one,
  agents expand text monotonically; clarity improvements must be paid for by compression elsewhere.
- **Every pass ends in registration.** What changed, why, what was verified, and what the user ratified — written
  down in the session or handoff file, so the next session starts from the record rather than from the diff.

## Stage 1 — Compression to journal format

Trigger: the research is mostly done and a target venue is chosen. Create a new version of the paper file
(`paper_vN+1.tex`) rather than editing in place; the previous version is the fallback.

Inputs: the journal's format rules. Defaults used in the prompts: abstract 150 words, main text about 5,200
words, display items counted. Edit the defaults at the top of the prompts for the actual venue.

One failure mode dominates this stage and is worth naming before any prompt is run. AI assistants frame
results below what the evidence supports as a matter of training, and compression amplifies the bias: asked
to shorten a text, an assistant cuts the strength and keeps the caveats, because a caveat looks like content
and confidence looks like decoration. Review every compressed section for the direction of what was removed,
not only the count. Compression should remove scaffolding — redundancy, throat-clearing, repeated framing —
and leave the plain statements of verified results standing.

The stage runs in three steps, one prompt each:

1. **Audit** — measure the current state: words per section, abstract length, display items, table/figure
   inventory. No edits.
2. **Plan** — propose per-section budgets and what compresses versus what moves to the SI, for the human to
   approve before any text is touched. The plan is a decision list, not a diff.
3. **Execute** — compress section by section against the approved budgets, registering every move. Compile after
   each section, check references, update the claims checker.

Prompt pack: `templates/prompts/compression/`.

## Stage 2 — Clarity rewriting

Trigger: the compressed draft exists. The unit of work is one paragraph or short section at a time, never the
whole paper at once.

The pass is built on one observation: comprehension is the bottleneck and cannot be delegated. The agent's job
is to make the human's judgement fast and well-informed, not to approve its own edits. Four steps:

1. **Breakdown** — a long explanation of the passage: what it is for in the paper's argument, the machinery the
   text uses without pausing on it (populations, filters, operational definitions), the logic chain sentence by
   sentence, hidden assumptions, friction points ranked. No edits.
2. **Constrained rewrite** — clearer text at the word budget (parity by default, at most +10% when granted),
   with a changelog for every change and accuracy flags that separate measurement from interpretation.
3. **Refinement** — the human reacts to specific sentences; only those are reworked.
4. **Registration** — the approved text goes verbatim into the handoff file with its approval status, explicit
   do-not-reintroduce notes for every deliberate deletion, and the constraints for whoever applies it.

Prompt pack: `templates/prompts/clarity/`. Handoff file: `templates/clarity_handoff.md`.

## Stage 3 — SI-move triage

Trigger: the draft is clear but still over the word limit.

Clarity rewriting compresses within sections; triage removes whole sections from the main text. The analysis is
cost against contribution: what each section costs in words and display items against what it adds to the story
a referee must receive. The output is a ranked proposal of move candidates, each with the rationale, the
cross-references that break, and the SI-integration work required. The human decides; nothing moves
automatically. A move is executed with the same registration discipline as compression.

Prompt pack: `templates/prompts/triage/`.

## Stage 4 — Independent review

Trigger: the structure is final. A reviewer pass reads the paper as an external careful reader: overclaims,
consistency of numbers across abstract/text/SI/captions, arithmetic, captions that stand alone, undefined
terms. This is critique, not rewriting — the output is a findings list the human disposes of one by one, and
fixes go through the clarity workflow where they touch prose. The reviewer playbook, `templates/prompts/review/PI_SIMULATOR.md`,
is a separate artefact of this kit and is not part of this document.

## What the pipeline is not

- Not a replacement for the research-phase writing rules of docs 01–04, which continue to apply inside every
  stage (registration, placeholders, results files).
- Not a license for wholesale rewriting. Every pass works in small units with human approval; the human is the
  author, the agent is the instrument.
- Not linear in practice. A triage decision can send a section back to compression; a review finding can send a
  paragraph back to clarity. The stages are a default order, not a straitjacket — but a backwards step is taken
  deliberately, not drifted into.
