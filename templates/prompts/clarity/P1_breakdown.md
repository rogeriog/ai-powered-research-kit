# Clarity P1 — breakdown: understand before rewriting

Paste this prompt to the agent, filling the brackets. One passage at a time:
a paragraph or short section, never the whole paper.

---

I want to understand this passage deeply so that I can decide what edits it needs. Give me a
long, detailed explanation. Do not edit anything and do not propose a rewrite yet.

Passage: [file path, section or paragraph name, line range if useful]

Before explaining:

1. Re-read the passage fresh from the file — it may have been edited since any previous
   session. Do not rely on memory of earlier versions.
2. Read the constraint files that govern this text: [AGENTS.md, Paper/AGENTS.md,
   reports/.../STYLE_CANON.md, revision registers in reports/]. Several passages have been
   through multiple rounds; do not treat as broken something that is a ratified decision.
3. Where the passage depends on data, verify the numbers against the results files
   [or reproducibility/claims.toml] before building the explanation on them. If a number
   cannot be traced, say so explicitly — that is itself a finding.

Then explain, in this order:

- **What the passage is for.** Its role in the paper's argument and in its section: what it
  must establish for later passages to work, and what earlier passages it depends on.
- **The machinery.** The definitions, populations, filters, baselines, and operational
  choices the text uses but does not pause on. Name every implicit population or subset
  with its size. State what the reader must hold in working memory to parse each sentence.
- **The logic chain.** Sentence by sentence or cluster by cluster: what each does, what it
  assumes the reader knows, where the reasoning is compressed.
- **Hidden assumptions and design decisions** that are load-bearing but unstated.
- **Friction points, ranked.** Where a careful reader gets lost and why: unnamed
  populations, interleaved lines of argument, orphans (facts whose function is nowhere
  stated), numbers juxtaposed without their relationship, forward references to machinery
  not yet introduced, defensive bookkeeping that interrupts the argument.

Be concrete. Quote the exact phrases that cause trouble. I will use your breakdown to decide
the edits myself.
