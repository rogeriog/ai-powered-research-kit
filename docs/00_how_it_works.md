# 0. How it works: the kit in use, end to end

Read this first. The other documents say what each piece is; this one says how a project actually lives with
them — what the human does, what the agent does, and when.

The central thing to understand: the kit is not software the agent runs. It is a behavioural scaffold. Most of
it works because agents auto-read instruction files at the start of every session, and because the human pastes
the right prompt at the right moment.

## Setup (once, about half an hour, mostly the human)

1. Copy `templates/AGENTS.md` to the repository root as `AGENTS.md` and fill in the `<ADAPT>` sections:
   environments, cluster, paper paths. This is the load-bearing step. Claude Code, Codex, Cursor and other
   agents read root-level instruction files automatically at session start, so everything in this file governs
   every session without being repeated. Keep the general sections as written.
2. Create `reproducibility/` with `templates/claims.toml` (edit the `[config]` table) and copy the four tools
   into it, or keep them in `tools/` and pass `--manifest`.
3. Add `templates/latex/provenance_macros.tex` to the paper preamble. Pending numbers and unverified references
   now print in red.
4. Create `reports/PLACEHOLDERS.md` from the template. Copy `templates/STYLE_CANON.md` into `reports/` — it
   starts nearly empty and grows by accumulation.
5. Run the `example/` loop once, so you have seen what passing looks like.

While setting up, keep in mind the three tiers of the kit's files — configure once, grow over time, use as-is —
described in the README. The setup steps above are the first tier; the style canon and the reviewer playbook you
have just copied belong to the second, and what happens to them over the life of the project differs: the canon
accumulates rulings as you make them, the playbook is extended only by your explicit decision.

## Phase 1 — research-parallel writing (months; the default state)

Here the kit is passive. You invoke nothing; the `AGENTS.md` rules govern how the agent works.

- You ask for an experiment. The agent must state a verifiable plan first, smoke-test before any full job, and
  report numbers rather than adjectives. Before anything expensive it gives you the breakdown — configurations,
  time per unit, total hours, cheaper alternatives — and waits for approval.
- The experiment writes a dated results file that is never overwritten. When a number goes into the paper, the
  agent registers it in `claims.toml`, and `add_claims.py` refuses if the data does not produce the value. The
  agent literally cannot register a number it invented or misremembered.
- A number that does not exist yet is `\tbdval{LABEL}`, prints red in the compiled PDF, and sits in the
  placeholder ledger with the file and key that will hold it. This kills the two worst failure modes of
  AI-assisted drafting: invented plausible numbers, and stale numbers silently surviving reruns.
- New references carry `\verifyref{URL}` in red until you check them by hand.
- Writing in this phase is registration writing (see the writing-stance section of `AGENTS.md`): plain,
  unpolished, with population and uncertainty attached, no framing investment. The paper grows as a record of
  the research, the main/supplementary division loose. Hedged writing is acceptable here.
- When you correct the agent's framing, the ruling goes into the style canon as an approved/rejected pair. This
  is the compounding mechanism: your taste becomes written law that every future session reads. Without it you
  re-correct the same mistakes every session.

The human's ongoing obligations: keep the checker passing (`check_claims.py --tex`), verify references
occasionally, and feed the canon.

## Phase 2 — the publication pipeline (weeks, once the research is mostly done)

Now the kit becomes active: you paste prompts from `templates/prompts/` in sequence, each pack numbered P1, P2,
P3 in the order they are meant to run in one continuing session. `docs/05_publication_pipeline.md` is the full
description; in outline:

1. **Compression.** P1 audits the draft against the journal format — and marks the paper's entry into the
   pipeline, the moment the anti-deflation writing rules switch on. P2 proposes per-section word budgets as a
   decision list; nothing is cut without your approval. P3 executes one section at a time, stopping after each.
2. **Clarity.** For each hard passage: P1 produces a comprehension breakdown (no edits); you react; P2 rewrites
   inside the word budget with numbers frozen and a changelog; P3 reworks only the sentences you object to;
   P4 registers the approved text.
3. **Triage.** P1 analyses what each section costs against what it contributes; P2 proposes supplementary moves
   as a decision list. Nothing moves automatically.
4. The handoff file (from `templates/clarity_handoff.md`, kept in `reports/`) accumulates verbatim approved
   texts and do-not-reintroduce notes. This is what makes the process survive across sessions and across
   different agents: agents are stateless and will otherwise revert your decisions.

## Phase 3 — independent review (the final week)

Paste `templates/prompts/review/PI_SIMULATOR.md` into a fresh session and ask it to review the manuscript, the supplementary, and any
companion documents. Fresh matters: an agent reviewing its own prose in the same context is marking its own
homework. The simulator runs ordered passes — story and claims first, then the evidence audit, arithmetic
recomputation, captions, references, line editing — and produces a findings list ordered by severity. You
dispose of the findings one by one; where a fix touches prose, it goes back through the clarity workflow rather
than letting the reviewer rewrite directly.

Then submission: redefine the two macros as empty, the checker must pass, nothing red anywhere, and the
simulator's pre-submission checklist covers the rest (compiling documents, live links, co-author green lights).

## What makes it work, honestly assessed

- The enforcing parts are the tools, not the documents. `add_claims.py` refusing wrong values, and the red
  macros, are the only pieces an agent cannot quietly ignore. Everything else is instruction-following —
  effective because agents follow instructions well, but not guaranteed. The defence in depth is the checker:
  even if an agent bypasses registration, `--tex` mode catches paper numbers that do not match the data.
- The highest-friction point in adoption is the discipline cost at the start: interactive computations must
  become scripts, and results files impose structure. Expect the first week to feel slower. The payoff arrives
  the first time someone asks where a number comes from five months in — or when a rerun changes the data and
  the checker lists exactly which printed sentences are now wrong.
- The most fragile part is human: the style canon and the handoff file only compound if rulings are actually
  written into them. The kit cannot force that.
- The kit assumes one main paper per repository, in LaTeX. Multi-paper repositories or non-LaTeX writing need
  adaptation of paths and macros.
